"""Select new review identities from an archived collector frame, never by score."""
import argparse
import hashlib
import json
from pathlib import Path
from compare_development import identity_keys,legal_name
from evaluate_unum_fresh import load_setup,ROOT,sha


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--out',type=Path,required=True);parser.add_argument('--setup-commit',required=True);args=parser.parse_args()
    if args.out.exists():raise ValueError('Preserve earlier selections; output must be new')
    p=load_setup()
    registry=json.loads((ROOT/'outputs/final_test_boundary_2026-10-06/registry.json').read_text())
    prior=json.loads((ROOT/'outputs/final_review_2026-10-09/review-packet.json').read_text())['records']
    keys={tuple(k) for r in registry['records'] for k in r['identity_keys']}
    for r in prior:
        keys.update(identity_keys(r));keys.update(('name',legal_name(n)) for n in r.get('aliases',[]))
    ids={r['stable_company_id'] for r in prior}
    frame=json.loads((ROOT/'outputs/final_review_2026-10-09/selection.json').read_text())
    candidates=[];excluded=[]
    for r in frame['reconciled_candidates']:
        candidate={'company':r['company'],'source_urls':r['source_urls'],'features':{},'description_url':None}
        rowkeys=set(identity_keys(candidate))|{('name',legal_name(n)) for n in r['aliases']}
        overlap=rowkeys&keys
        if r['stable_company_id'] in ids or overlap:
            excluded.append({'company':r['company'],'stable_company_id':r['stable_company_id'],'reason':'prior reviewed identity','matching_keys':sorted(overlap)})
            continue
        copy={k:v for k,v in r.items() if k not in {'review_id','order'}}
        copy['order']=hashlib.sha256((str(p['selection_seed'])+'|'+r['stable_company_id']).encode()).hexdigest();candidates.append(copy)
    selected=[]
    for stratum,n in p['strata'].items():
        pool=sorted([r for r in candidates if r['source_group']==stratum],key=lambda r:r['order'])
        if len(pool)<n:raise ValueError('Insufficient unseen candidates')
        selected+=pool[:n]
    selected.sort(key=lambda r:r['order'])
    for i,r in enumerate(selected,1):r['review_id']=f'U5-{i:03}'
    result={'protocol_version':p['version'],'setup_commit_before_selection':args.setup_commit,
            'snapshot_generated_at':frame['snapshot_generated_at'],'sampling_window':frame['window'],
            'selection_seed':p['selection_seed'],'candidate_counts':{s:sum(r['source_group']==s for r in candidates) for s in p['strata']},
            'records':selected,'prior_review_exclusions':excluded,'remaining_candidate_order':{s:[{'stable_company_id':r['stable_company_id'],'company':r['company'],'order':r['order']} for r in sorted(candidates,key=lambda x:x['order']) if r['source_group']==s and r not in selected] for s in p['strata']}}
    args.out.mkdir(parents=True);(args.out/'selection.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    for r in selected:print(r['review_id'],r['source_group'],r['company'])


if __name__=='__main__':main()
