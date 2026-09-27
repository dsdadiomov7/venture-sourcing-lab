"""Build a larger blinded source-screening queue without manufacturing human labels."""
import json
import random
from collections import Counter, defaultdict
from pathlib import Path
from .annotation import DIMENSIONS
from .expanded_discovery import audit, title_key
from .focused_study import fingerprint
from .normalize import normalize_company_name


def select_sample(rows, pilot_records, target=300, control_fraction=.2):
    if target < 1 or not 0 <= control_fraction <= 1: raise ValueError('Invalid sample settings')
    pilot_ids={r.get('id') for r in pilot_records}
    pilot_urls={r.get('source_url') for r in pilot_records}
    pilot_names={normalize_company_name(r.get('company_name') or r.get('company','')) for r in pilot_records} - {''}
    candidates=[]
    for row in sorted(rows,key=lambda r:r['id']):
        name=normalize_company_name(row.get('company_name',''))
        if row['id'] in pilot_ids or row['source_url'] in pilot_urls or name and name in pilot_names: continue
        if row['eligibility']['status']=='excluded' or not row['headline_financing_signal']: continue
        # Broad controls must disclose an eligible stage; unknown focus stages can be resolved.
        if row['sampling_scope']=='control' and row['eligibility']['status']!='eligible': continue
        candidates.append(row)
    random.Random(20260927).shuffle(candidates)
    pools={'focus':[], 'control':[]};seen_names=set();seen_titles=set();seen_groups=set()
    # Focus membership takes precedence when alternate coverage falls into both pools.
    candidates.sort(key=lambda r:r['sampling_scope']!='focus')
    for row in candidates:
        name=normalize_company_name(row.get('company_name',''));title=title_key(row);group=row['provisional_round_group']
        if (name and name in seen_names) or title in seen_titles or group in seen_groups: continue
        seen_names.add(name);seen_titles.add(title);seen_groups.add(group)
        pools[row['sampling_scope']].append(row)
    control_target=round(target*control_fraction)
    selected=pools['focus'][:target-control_target]+pools['control'][:control_target]
    # Do not fill a focus shortfall with unrelated controls just to claim a target.
    if len(pools['control'])<control_target:
        selected=pools['focus'][:target-len(pools['control'])]+pools['control']
    random.Random(42).shuffle(selected)
    return selected, {'target':target,'selected':len(selected),'shortfall':max(0,target-len(selected)),
        'available_provisional_groups':{k:len(v) for k,v in pools.items()},
        'selected_scope_counts':dict(Counter(r['sampling_scope'] for r in selected)),
        'selected_eligibility_counts':dict(Counter(r['eligibility']['status'] for r in selected)),
        'selected_unresolved_names':sum(not r.get('company_name') for r in selected),
        'sampling_seed':20260927,'control_fraction_target':control_fraction,
        'identity_status':'Provisional, one extracted company name per queue where known; aliases and unresolved names may still overlap. Resolve before splitting.',
        'human_labels':0,'verified_company_rounds':0,'model_metrics':None}


def prepare_expanded(dataset, thesis, pilot_records, output, target=300, batch_size=50):
    if batch_size<1: raise ValueError('Batch size must be positive')
    output=Path(output)
    if output.exists(): raise FileExistsError('Refusing to overwrite review output')
    audit_report=audit(dataset['records'],thesis,dataset['as_of'])
    selected,summary=select_sample(dataset['records'],pilot_records,target)
    source_hash=fingerprint(dataset)
    output.mkdir(parents=True)
    template=(Path(__file__).resolve().parents[2]/'templates/focused_reviewer.html').read_text()
    template=template.replace('VENTURE SOURCING LAB · RESEARCH PILOT','VENTURE SOURCING LAB · EXPANDED SOURCE SCREENING')
    template=template.replace('Draft rubric, not a final benchmark.', 'Source-screening queue with a draft rubric, not a final benchmark. Complete calibration before final labeling.')
    template=template.replace('Earlier announcement for this round ↗', 'Related coverage — company/round match unverified ↗')
    template=template.replace('<h2 id="company"></h2>', '<h2 id="company"></h2><p id="headline"></p>')
    template=template.replace("$('company').textContent=r.company;", "$('company').textContent=r.company;$('headline').textContent=r.title;")
    groups=defaultdict(list)
    for r in dataset['records']: groups[r['provisional_round_group']].append(r)
    batches=[]
    for offset in range(0,len(selected),batch_size):
        batch_id=f'batch_{offset//batch_size+1:02d}'
        directory=output/batch_id;directory.mkdir()
        batch=selected[offset:offset+batch_size]
        for reviewer in ('R1','R2'):
            records=[]
            for r in batch:
                related=[s['source_url'] for s in groups[r['provisional_round_group']] if s['id']!=r['id']]
                records.append({'id':r['id'],'record_id':r['id'], 'title':r['title'], 'company':r.get('company_name') or 'Company name needs verification',
                    'source_url':r['source_url'],'published_date':r['published_date'],'publication_date':r['published_date'],
                    'related_sources':related,'dimension_scores':{d:None for d in DIMENSIONS},'uncertainty_flag':False,
                    'metadata_correction':'','source_verified':False,'verified_stage':None,'eligibility_decision':None,
                    'relevance_label':None,'evidence':'','rationale':'','review_status':'pending','reviewed_at':None})
            random.Random(reviewer+batch_id).shuffle(records)
            packet={'schema_version':1,'dataset_id':dataset['dataset_id']+'-'+batch_id,'dataset_sha256':source_hash,
                'reviewer_id':reviewer,'rubric_version':thesis['version'],'thesis_version':thesis['version'],
                'phase':'expanded_source_screening','records':records}
            (directory/f'reviewer_{reviewer}.json').write_text(json.dumps(packet,indent=2)+'\n')
            safe=json.dumps(packet).replace('<',chr(92)+'u003c').replace('&',chr(92)+'u0026')
            (directory/f'reviewer_{reviewer}.html').write_text(template.replace('__PACKET_JSON__',safe))
        batches.append({'batch':batch_id,'records':len(batch),'ids':[r['id'] for r in batch]})
    summary.update(dataset_sha256=source_hash,dataset_id=dataset['dataset_id'],batch_size=batch_size,batches=batches)
    (output/'review_plan.json').write_text(json.dumps(summary,indent=2)+'\n')
    (output/'collection_audit.json').write_text(json.dumps({**dataset.get('audit',{}),**audit_report},indent=2)+'\n')
    links='\n'.join(f"| {b['batch']} | {b['records']} | [R1]({b['batch']}/reviewer_R1.html) | [R2]({b['batch']}/reviewer_R2.html) |" for b in batches)
    (output/'README.md').write_text(
        '# Expanded source-screening queue\n\n'
        f"{summary['selected']} additional candidates in {len(batches)} batches, against a target of {target} "
        f"(shortfall: {summary['shortfall']}). Existing calibration packets are preserved.\n\n"
        'These are provisional candidate sources, not verified unique companies or completed labels. '
        'The queue excludes known pilot IDs, URLs and extracted company names; aliases still require human resolution. '
        'Unknown stages must be resolved before inclusion in the eligible corpus. Broad controls are deliberate relevance negatives/adjacencies, not claimed insurance opportunities.\n\n'
        'Download each HTML file and open locally. R1 and R2 independently review the same candidates in different orders. '
        'Finish rubric calibration before final labels. Follow source links; export progress before closing. '
        'Do not read the other reviewer’s answers or model predictions. Related links are provisional company/stage matches.\n\n'
        '| Batch | Candidates | Reviewer 1 | Reviewer 2 |\n|---|---:|---|---|\n'+links+'\n\n'
        'Use `scripts/compare_focused_reviewers.py` with `--blank-packets` pointing to the relevant batch directory '
        'to validate exports and measure agreement. Final adjudication and canonical company/round resolution remain human work.\n\n'
        'See `review_plan.json` for selection provenance and `collection_audit.json` for all denominators. '
        'Neither the 300-review planning target nor raw news counts establish statistical adequacy. '
        'Training still requires permitted original text, human labels and a frozen company-separated split.\n')
    return summary
