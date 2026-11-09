"""Independently recompute classification and tie-aware ranking from saved predictions."""
import json,hashlib
from pathlib import Path
from collections import Counter
import numpy as np
R=Path(__file__).resolve().parents[1];O=R/'outputs/error_refinement68_2026-11-09'
read=lambda p:json.loads(p.read_text());sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 cfg=read(O/'protocol.json')
 for p,h in cfg['input_sha256'].items():assert sha(R/p)==h,p
 preds=read(O/'predictions.json')['records'];m=read(O/'metrics.json');assert len(preds)==2040
 folds=read(R/'outputs/development68_setup_2026-11-09/folds.json')['assignments'];splits={(f['seed'],f['fold']):f for f in folds};labels=['Low','Medium','High']
 for p in preds:assert p['review_id'] in splits[p['seed'],p['fold']]['validation_ids'];assert abs(sum(p['probabilities'])-1)<1e-12
 for q in m['repetitions']:
  pp=[p for p in preds if (p['seed'],p['method'])==(q['seed'],q['method'])];assert len(pp)==68==len({p['review_id'] for p in pp});cm=np.zeros((3,3),int)
  for p in pp:cm[labels.index(p['actual']),int(np.argmax(p['probabilities']))]+=1
  tp=cm[1:,1:].sum();fp=cm[0,1:].sum();fn=cm[1:,0].sum();mf=np.mean([2*cm[i,i]/(cm[i,:].sum()+cm[:,i].sum()) for i in range(3)])
  for k,v in dict(precision=tp/(tp+fp),recall=tp/(tp+fn),macro_f1=mf,fp=fp,fn=fn).items():assert abs(q[k]-v)<1e-12
 for q in m['fold_ranking']:
  pp=[p for p in preds if (p['seed'],p['fold'],p['method'])==(q['seed'],q['fold'],q['method'])];g=np.array([{'Low':0,'Medium':1,'High':3}[p['actual']] for p in pp]);s=np.array([p['probabilities'][1]+3*p['probabilities'][2] for p in pp]);order=np.argsort(-s);start=0;dcg=0;credit=0
  while start<len(order):
   end=start+1
   while end<len(order) and s[order[end]]==s[order[start]]:end+=1
   positions=range(start,min(end,10));dcg+=g[order[start:end]].mean()*sum(1/np.log2(i+2) for i in positions);credit+=np.mean(g[order[start:end]]>0)*len(positions);start=end
  ideal=sum(x/np.log2(i+2) for i,x in enumerate(sorted(g,reverse=True)[:10]))
  for k,v in dict(precision_at_10=credit/10,recall_at_10=credit/sum(g>0),ndcg_at_10=dcg/ideal).items():assert abs(q[k]-v)<1e-10
 for a in read(O/'error-audit.json')['records']:
  pp=[p for p in preds if p['method']==a['method'] and p['review_id']==a['review_id']];hist=Counter(labels[int(np.argmax(p['probabilities']))] for p in pp);assert dict(hist)==a['prediction_counts'];assert sum(hist.values())==10;assert 10-hist[a['actual']]==a['class_errors_out_of_10']
 old=read(R/'outputs/operating68_comparison_2026-11-09/predictions.json')['records'];assert [p for p in preds if p['method']!='soft_indicators']==old
 # Summary is a mean over repeats for classification and folds for ranking.
 for method,s in m['summary'].items():
  for k,v in s.items():
   source=m['fold_ranking'] if k.endswith('at_10') else m['repetitions'];assert abs(v-np.mean([q[k] for q in source if q['method']==method]))<1e-12
 result=dict(status='passed',classification_groups=30,ranking_groups=120,company_error_profiles=204,probability_rows=2040,prior_predictions_unchanged=True,input_hashes_verified=True)
 (O/'verification.json').write_text(json.dumps(result,indent=2)+'\n');print(result)
if __name__=='__main__':main()
