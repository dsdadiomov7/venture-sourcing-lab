"""Independent verification of stored diagnostic/development outputs; no new fits."""
import json,hashlib,math
from pathlib import Path
from collections import Counter
import numpy as np
R=Path(__file__).resolve().parents[1];O=R/'outputs/buyer_workflow80_2026-11-16';A=R/'outputs/h14_error_audit_2026-11-16'
def read(p):return json.loads(p.read_text())
records=read(O/'predictions.json')['records'];saved=read(O/'metrics.json');assert len(records)==800
cl=['Low','Medium','High'];gains={'Low':0,'Medium':1,'High':3};outputs={}
for arm,key in [('baseline','baseline'),('buyer_aware','candidate')]:
 rr=[r for r in records if r['arm']==arm];assert len(rr)==400 and len({(r['seed'],r['review_id']) for r in rr})==400
 stats=[]
 for seed in sorted({r['seed'] for r in rr}):
  rows=[r for r in rr if r['seed']==seed];assert len(rows)==80;cm=np.zeros((3,3),int)
  for r in rows:
   assert np.isfinite(r['probabilities']).all() and abs(sum(r['probabilities'])-1)<1e-12
   assert r['predicted']==cl[int(np.argmax(r['probabilities']))];cm[cl.index(r['actual']),cl.index(r['predicted'])]+=1
  f1=np.mean([2*cm[i,i]/(cm[i].sum()+cm[:,i].sum()) if cm[i].sum()+cm[:,i].sum() else 0 for i in range(3)])
  tp=int(cm[1:,1:].sum());precision=tp/int(cm[:,1:].sum());recall=tp/int(cm[1:,:].sum());p10=[];ndcg=[]
  for fold in sorted({r['fold'] for r in rows}):
   ff=[r for r in rows if r['fold']==fold];assert len(ff)==20
   buckets={}
   for r in ff:
    p=r['probabilities'];s=round(p[1]+3*p[2],12);buckets.setdefault(s,[]).append(gains[r['actual']])
   rank=0;hits=0;dcg=0
   for s,gg in sorted(buckets.items(),reverse=True):
    take=min(len(gg),max(0,10-rank));hits+=take*sum(g>0 for g in gg)/len(gg)
    dcg+=sum(gg)/len(gg)*sum(1/math.log2(pos+2) for pos in range(rank,rank+take));rank+=len(gg)
   ideal=sorted([gains[r['actual']] for r in ff],reverse=True)[:10];idcg=sum(g/math.log2(i+2) for i,g in enumerate(ideal));p10.append(hits/10);ndcg.append(dcg/idcg)
  stats.append(dict(macro_f1=float(f1),precision=precision,recall=recall,medium_recall=float(cm[1,1]/cm[1].sum()),precision_at_10=float(np.mean(p10)),ndcg_at_10=float(np.mean(ndcg))))
 means={k:float(np.mean([s[k] for s in stats])) for k in stats[0]}
 for k,v in means.items():assert abs(v-saved[key]['mean'][k])<1e-12,(arm,k)
 outputs[arm]=means
for r in read(A/'audit.json')['records']:
 for name,j in [('Medium_vs_Low',1),('High_vs_Low',2)]:assert abs(math.log(r['probabilities'][j]/r['probabilities'][0])-r['feature_attributions'][name]['margin'])<1e-12
v=dict(predictions_verified=800,arms=2,companies=80,repeated_group_folds=20,independent_metric_calculations_match=True,audit_margins_match_saved_probabilities=True,no_h14_rescore=True,baseline_reproduction_max_probability_difference=read(O/'decision.json')['baseline_reproduction_max_probability_difference'],passed_development_gate=False,note='P@10 equal within floating point tolerance; NDCG decline independently fails prespecified gate.')
(O/'validation.json').write_text(json.dumps(v,indent=2)+'\n');print(json.dumps(v,indent=2))
