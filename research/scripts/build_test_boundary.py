"""Build exclusions from all reviewed and historical pilot records; screen new packets.

python research/scripts/build_test_boundary.py --output /new/directory
Optional --candidates packet.json screens rows using the development-dataset schema.
Passing automated checks is provisional: aliases and issuer identities need review.
"""
import argparse
import json
from pathlib import Path
from compare_development import ROOT,identity_keys,save,sha,group_rows

def build(root):
    paths=['outputs/development_2026-10-06/development-dataset.json',
        'data/pilot/announcements.json','outputs/life_health_2026-09-27/pilot_registry.json']
    dev,original,pilot=[json.loads((root/p).read_text()) for p in paths]
    records=[{'id':r['review_id'],'origin':r['batch'],'company':r['company'],'identity_keys':identity_keys(r)} for r in dev['records']]
    for source,data in [('original_pilot',original),('discovery_pilot',pilot)]:
        for r in data['records']:
            row={'company':r.get('company',r.get('company_name','')),'source_urls':[r['source_url']],
                'description_url':None,'description_sourced':False,'features':{}}
            records.append({'id':source+':'+r['id'],'origin':source,'company':row['company'],'identity_keys':identity_keys(row)})
    return {'status':'exclusion_registry_not_a_selected_final_test','records':records,
        'input_sha256':{p:sha((root/p).read_bytes()) for p in paths},
        'limitation':'Some historical names are missing or provisional. URL/name/CIK screening cannot rule out all aliases. Verify identities before freezing a final sample.'}

def screen(candidates,registry):
    rows=candidates['records'];ids=[r['review_id'] for r in rows]
    if len(set(ids))!=len(ids):raise ValueError('Duplicate candidate IDs')
    index={}
    for r in registry['records']:
        for key in r['identity_keys']:
            index.setdefault(tuple(key),set()).add(r['id'])
    checks=[]
    for r in rows:
        if not r.get('company','').strip() or not r.get('source_urls'):
            raise ValueError('Each candidate needs a company and source URL')
        if r.get('grade') is not None or r.get('label') is not None:
            raise ValueError('Fresh test selection cannot contain relevance labels')
        collisions={rid for key in identity_keys(r) for rid in index.get(key,set())}
        checks.append({'review_id':r['review_id'],'company':r['company'],
            'status':'excluded_prior_exposure' if collisions else 'provisional_requires_alias_and_issuer_review',
            'prior_records':sorted(collisions)})
    group_rows(rows)
    groups={}
    for r in rows:groups.setdefault(r['group'],[]).append(r['review_id'])
    return {'records':checks,'duplicate_candidate_groups':[v for v in groups.values() if len(v)>1],
        'status':'screened_not_finalized','no_test_labels_read':True}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',required=True,type=Path)
    p.add_argument('--candidates',type=Path)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    registry=build(ROOT);save(a.output/'registry.json',registry)
    if a.candidates:
        result=screen(json.loads(a.candidates.read_text()),registry)
        result['candidate_packet_sha256']=sha(a.candidates.read_bytes())
        save(a.output/'screening.json',result)
    print(json.dumps({'excluded_source_rows':len(registry['records']),'status':registry['status']}))

if __name__=='__main__':main()
