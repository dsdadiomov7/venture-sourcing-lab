"""Load news and SEC as one provenance-preserving discovery pool; no automatic entity merge."""
import json
import random
from pathlib import Path
from .annotation import DIMENSIONS
from .focused_study import fingerprint
from .sec import normalized_name


def load_discovery(path):
    path=Path(path); payload=json.loads(path.read_text())
    if payload.get('schema')!='combined-discovery-manifest-v1':return payload
    records=[];seen=set();parts={}
    for source in payload['sources']:
        relative=Path(source['path'])
        if relative.is_absolute():raise ValueError('Source paths must be relative')
        p=(path.parent/relative).resolve()
        if not p.is_relative_to(path.parent.resolve()):raise ValueError('Source must be beside manifest or in a subdirectory')
        d=json.loads(p.read_text())
        if fingerprint(d)!=source['dataset_sha256']:raise ValueError('Source dataset hash changed')
        if d['as_of']!=payload['as_of']:raise ValueError('Source date scopes differ')
        parts[source['source_kind']]=d
        for r in d['records']:
            if r['id'] in seen:raise ValueError('Duplicate ID across sources')
            seen.add(r['id']);records.append({**r,'source_kind':source['source_kind']})
    if set(parts)!={'news','sec'}:raise ValueError('Both news and SEC components are required')
    if parts['sec']['news_dataset_sha256']!=fingerprint(parts['news']):raise ValueError('SEC links refer to different news snapshot')
    return {**payload,'records':records,'candidate_links':parts['sec']['candidate_links']}


def create_manifest(news_path,sec_path,output):
    output=Path(output);news_path=Path(news_path).resolve();sec_path=Path(sec_path).resolve()
    news=json.loads(news_path.read_text());sec=json.loads(sec_path.read_text())
    if news['as_of']!=sec['as_of'] or sec['news_dataset_sha256']!=fingerprint(news):raise ValueError('Component mismatch')
    if not sec['records']:raise ValueError('Cannot call an empty SEC result a combined dataset')
    manifest={'schema':'combined-discovery-manifest-v1','dataset_id':'life-health-combined-'+news['as_of'],'as_of':news['as_of'],
        'model_input_eligible':False,'sources':[
            {'source_kind':kind,'path':str(p.relative_to(output.parent.resolve())),'dataset_sha256':fingerprint(d),'records':len(d['records'])}
            for kind,p,d in [('news',news_path,news),('sec',sec_path,sec)]],
        'audit':{'news_records':len(news['records']),'sec_filings':len(sec['records']),'combined_source_records':len(news['records'])+len(sec['records']),
                 **{k:v for k,v in sec['audit'].items() if k not in ('sec_filings',)}},
        'link_policy':'Exact normalized names within 90 days produce reviewable links only. No company or round is merged; stage and amount never copied from news to a filing.',
        'limitation':'Source records are not unique companies or verified early-stage insurance deals. A filing date does not establish recent funding.'}
    with output.open('x') as f:json.dump(manifest,f,indent=2);f.write('\n')
    return manifest


def prepare_sec_review(combined, thesis, pilot_records, output, target=50):
    output=Path(output)
    if target < 1:raise ValueError('Target must be positive')
    if output.exists():raise FileExistsError('Refusing to overwrite review packets')
    pilot_names={normalized_name(r.get('company_name') or r.get('company','')) for r in pilot_records} - {''}
    news={r['id']:r for r in combined['records'] if r['source_kind']=='news'}
    candidates=[r for r in combined['records'] if r['source_kind']=='sec' and
        r['filing_retrieval_status']=='retrieved' and r['eligibility']['reason']=='stage_and_insurance_use_case_unconfirmed' and
        normalized_name(r['company_name']) not in pilot_names]
    random.Random(20260928).shuffle(candidates)
    # Prefer SEC discoveries with no match in the loaded news snapshot; one primary issuer per queue.
    candidates.sort(key=lambda r:bool(r['candidate_news_ids']))
    selected=[];seen=set()
    for r in candidates:
        if r['cik'] in seen:continue
        seen.add(r['cik']);selected.append(r)
        if len(selected)>=target:break
    output.mkdir(parents=True)
    template=(Path(__file__).resolve().parents[2]/'templates/focused_reviewer.html').read_text()
    template=template.replace('VENTURE SOURCING LAB · RESEARCH PILOT','VENTURE SOURCING LAB · SEC SOURCE REVIEW')
    template=template.replace('Follow the discovery link and read the original announcement before labeling. Verify the company name, financing event, stage and date. Headline extraction and company-round consolidation are unverified.',
        'Read the SEC filing and check the issuer. Form D does not establish Seed/Series A/Series B, a life/health insurance use case, or a new funding round. Filing date is not the funding close date. Amount sold is cumulative issuer-reported securities sales. Use dated primary sources to resolve stage and business relevance; record their URLs in corrections. Leave uncertain labels blank.')
    template=template.replace('announced within the configured 90-day window','a verified new funding event within the configured 90-day window')
    template=template.replace('Source publication date:', 'SEC filing date:')
    template=template.replace('Open discovery link, then verify the original announcement ↗','Open original SEC filing ↗')
    template=template.replace('Earlier announcement for this round ↗','Possible related news — company and round match unverified ↗')
    template=template.replace('<h2 id="company"></h2>','<h2 id="company"></h2><p id="filingFacts" class="muted"></p>')
    template=template.replace("$('company').textContent=r.company;","$('company').textContent=r.company;$('filingFacts').textContent=r.filing_facts;")
    source_hash=fingerprint(combined);batches=[]
    for offset in range(0,len(selected),50):
        batch_name=f'batch_{offset//50+1:02d}';dest=output/batch_name;dest.mkdir();batch=selected[offset:offset+50]
        for reviewer in ('R1','R2'):
            records=[]
            for r in batch:
                sold=r['amount_sold'];offered=r['offering_amount']
                facts=f"SEC-reported industry: {r['industry_as_filed'] or 'Unspecified'}. First sale: {r.get('first_sale_date') or 'Unknown'}. Offered USD: {offered['usd'] or offered['status']}. Sold USD (cumulative): {sold['usd'] or sold['status']}. Stage: unconfirmed."
                records.append({'id':r['id'],'record_id':r['id'],'company':r['company_name'],'source_url':r['document_url'],
                    'published_date':r['filing_date'],'publication_date':r['filing_date'],'filing_facts':facts,
                    'related_sources':[news[n]['source_url'] for n in r['candidate_news_ids'] if n in news],
                    'dimension_scores':{d:None for d in DIMENSIONS},'uncertainty_flag':False,'metadata_correction':'',
                    'source_verified':False,'verified_stage':None,'eligibility_decision':None,'relevance_label':None,
                    'evidence':'','rationale':'','review_status':'pending','reviewed_at':None})
            random.Random(reviewer+batch_name).shuffle(records)
            packet={'schema_version':1,'dataset_id':combined['dataset_id']+'-sec-'+batch_name,'dataset_sha256':source_hash,
                'reviewer_id':reviewer,'rubric_version':thesis['version'],'thesis_version':thesis['version'],'phase':'sec_source_verification','records':records}
            (dest/f'reviewer_{reviewer}.json').write_text(json.dumps(packet,indent=2)+'\n')
            safe=json.dumps(packet).replace('<',chr(92)+'u003c').replace('&',chr(92)+'u0026')
            (dest/f'reviewer_{reviewer}.html').write_text(template.replace('__PACKET_JSON__',safe))
        batches.append({'batch':batch_name,'records':len(batch),'record_ids':[r['id'] for r in batch]})
    report={'dataset_id':combined['dataset_id'],'dataset_sha256':source_hash,'target':target,'selected':len(selected),
        'shortfall':max(0,target-len(selected)),
        'without_news_match_in_loaded_snapshot':sum(not r['candidate_news_ids'] for r in selected),
        'with_possible_news_match':sum(bool(r['candidate_news_ids']) for r in selected),'human_labels':0,'batches':batches,
        'notice':'No linked news is required for selection. No news match means absent from this snapshot, not absent from all press coverage. One primary CIK per queue; issuer aliases and links require human review. Stage/use case remain unconfirmed.'}
    (output/'review_plan.json').write_text(json.dumps(report,indent=2)+'\n')
    links='\n'.join(f"| {b['batch']} | {b['records']} | [R1]({b['batch']}/reviewer_R1.html) | [R2]({b['batch']}/reviewer_R2.html) |" for b in batches)
    (output/'README.md').write_text(
        '# SEC source review\n\n'
        f"{len(selected)} additional SEC candidates; {report['without_news_match_in_loaded_snapshot']} have no name match in the loaded news snapshot. "
        'A missing news match does not mean the issuer has no press coverage. These are source-verification candidates, not verified early-stage insurance deals.\n\n'
        'Download the HTML form and open it in Chrome or Safari. Use R1 for your review and R2 for a separate person’s independent review. '
        'The JSON files are saved-progress templates, not the forms to fill out. Click Download review progress before closing.\n\n'
        '| Batch | Candidates | Your form | Second reviewer |\n|---|---:|---|---|\n'+links+'\n\n'
        'Read the linked SEC document and the as-filed facts. Verify an eligible funding stage, a genuinely new funding event and a life/health insurance use case using dated primary evidence. '
        'Add source URLs and notes in corrections. Choose Insufficient evidence and leave the label blank when facts are unknown. '
        'A filing date is not a funding close date; cumulative securities sold is not an independently verified venture round amount.\n\n'
        'Original news review packets remain unchanged. The research guide is `research/docs/combined_sources.md`; '
        'the active pool is `research/data/life_health/combined_2026-09-27.json`. No human labels or model scores were generated.\n')
    return report
