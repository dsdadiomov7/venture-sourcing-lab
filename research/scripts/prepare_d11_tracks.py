"""Separate user-approved relevance targets without changing submitted ratings."""
import json,hashlib,collections
from pathlib import Path
from sklearn.model_selection import StratifiedKFold
R=Path(__file__).resolve().parents[1];O=R/'outputs/development68_setup_2026-11-09'
def read(p):return json.loads((R/p).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(O/n).write_text(json.dumps(v,indent=2)+'\n')
def main():
 if O.exists():raise RuntimeError('Preserve first version')
 paths=['outputs/evidence48_2026-11-06/dataset.json','outputs/d11_entity_workflow_review_2026-11-09/review-packet.json','outputs/d11_labels_2026-11-09/frozen-labels.json']
 old,packet,labels=map(read,paths);assert labels['packet_sha256']==sha(R/paths[1]);answers={x['review_id']:x for x in labels['answers']}
 operating=[dict(x,track='operating_capability',label_origin='prior_development') for x in old['records']];funds=[]
 for x in packet['records']:
  a=answers[x['review_id']];assert a['company']==x['company'];r={**x,'applicability':a['public_fit'],'reviewer_note':a['reviewer_note'],'label_origin':'D11 user review','training_eligible':True}
  if x['entity_type']=='investment_vehicle':r['track']='fund_interest';r['training_eligible']=False;funds.append(r)
  else:r['track']='operating_capability';operating.append(r)
 assert len(operating)==68 and len(funds)==10 and len({x['group_id'] for x in operating})==68
 O.mkdir();save('operating-dataset.json',dict(status='development_only',predictor_allowlist=['evidence_description'],target='operating capability applicability',records=operating));save('fund-dataset.json',dict(status='reviewed_interest_only_no_model',target='CVC fund interest',records=funds))
 folds=[];y=[x['applicability'] for x in operating]
 for seed in range(20261109,20261119):
  for f,(tr,va) in enumerate(StratifiedKFold(4,shuffle=True,random_state=seed).split(operating,y)):
   assert not {operating[i]['group_id'] for i in tr}&{operating[i]['group_id'] for i in va}
   folds.append(dict(seed=seed,fold=f,train_ids=[operating[i]['review_id'] for i in tr],validation_ids=[operating[i]['review_id'] for i in va]))
 save('folds.json',{'assignments':folds})
 save('decision.json',dict(user_decision='User accepted separate fund-interest and operating-workflow categories on 2026-11-09.',submitted_labels_modified=False,operating_n=68,operating_counts=dict(collections.Counter(y)),fund_n=10,fund_counts=dict(collections.Counter(x['applicability'] for x in funds)),fund_model_trained=False,entity_routing='Manual evidence annotation only; no automatic routing performance claimed.',scope='Offline research only; no site deployment or protected-test reuse.',input_sha256={p:sha(R/p) for p in paths},limitations=['Only ten fund examples: no fund ranking model justified.','Fund-interest statements indicate possible reviewer interest, not verified mandate fit.','Purposive company controls include mature/public/acquired businesses.','Cross-validation compares approaches on the same 68 companies; not controlled improvement over the prior 48-company population.','Reviewer notes and source/entity metadata excluded from inputs.','All 10 vehicles are routed to fund review, not labeled Low for operating relevance.']))
 print('Prepared 68 operating examples and 10 fund-interest examples.')
if __name__=='__main__':main()
