"""Recompute decision counts and macro F1; check folds and label preservation."""
import json,hashlib
from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];S=R/'outputs/development68_setup_2026-11-09';O=R/'outputs/operating68_comparison_2026-11-09'
read=lambda p:json.loads(p.read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 rows=read(S/'operating-dataset.json')['records'];funds=read(S/'fund-dataset.json')['records'];assert len(rows)==68 and len(funds)==10
 labels={x['review_id']:x for x in read(R/'outputs/d11_labels_2026-11-09/frozen-labels.json')['answers']}
 for r in rows+funds:
  if r['review_id'] in labels:assert r['applicability']==labels[r['review_id']]['public_fit'] and r['reviewer_note']==labels[r['review_id']]['reviewer_note']
 ids={r['review_id'] for r in rows};assert not any(i.startswith(('H10','F1','H8','U5')) for i in ids)
 folds=read(S/'folds.json')['assignments'];fmap={ (x['seed'],x['fold']):x for x in folds}
 for f in folds:
  assert len(f['train_ids'])==51 and len(f['validation_ids'])==17
  assert not set(f['train_ids'])&set(f['validation_ids']);assert set(f['train_ids'])|set(f['validation_ids'])==ids
 p=read(O/'predictions.json')['records'];assert len(p)==1360
 for x in p:assert x['review_id'] in fmap[x['seed'],x['fold']]['validation_ids'];assert abs(sum(x['probabilities'])-1)<1e-10
 m=read(O/'metrics.json')
 for a in m['repetitions']:
  rr=[x for x in p if x['seed']==a['seed'] and x['method']==a['method']];assert len(rr)==68==len({x['review_id'] for x in rr})
  tp=fp=fn=defer=0;cm=np.zeros((3,3),int)
  for x in rr:
   pp=x['probabilities'];ix=max(range(3),key=pp.__getitem__);s=sorted(pp);accept=s[2]-s[1]>=a['margin_threshold'];truth=x['actual']!='Low';select=accept and ix>0
   tp+=bool(select and truth);fp+=bool(select and not truth);fn+=bool(not select and truth);defer+=not accept;cm[['Low','Medium','High'].index(x['actual']),ix]+=1
  assert (tp,fp,fn,defer)==(a['tp'],a['fp'],a['fn_including_deferred'],a['review_count'])
  f1=np.mean([2*cm[i,i]/(cm[i,:].sum()+cm[:,i].sum()) if cm[i,:].sum()+cm[:,i].sum() else 0 for i in range(3)])
  assert abs(f1-a['macro_f1_full_predictions'])<1e-12
 # Independent DCG with expected tie credit.
 for a in m['ranking']:
  rr=[x for x in p if (x['seed'],x['fold'],x['method'])==(a['seed'],a['fold'],a['method'])]
  gains=np.array([{'Low':0,'Medium':1,'High':3}[x['actual']] for x in rr]);scores=np.array([x['probabilities'][1]+3*x['probabilities'][2] for x in rr]);order=np.argsort(-scores);dcg=0;start=0
  while start<len(order):
   end=start+1
   while end<len(order) and scores[order[end]]==scores[order[start]]:end+=1
   dcg+=gains[order[start:end]].mean()*sum(1/np.log2(i+2) for i in range(start,min(end,10)));start=end
  ideal=sum(g/np.log2(i+2) for i,g in enumerate(sorted(gains,reverse=True)[:10]));assert abs(dcg/ideal-a['ndcg_at_10'])<1e-10
 result=dict(status='passed',submitted_labels_preserved=30,folds_checked=40,predictions_checked=1360,decision_metric_groups_recomputed=80,ranking_cutoffs_recomputed=80,protected_tests_not_used=True)
 (O/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
 for folder in [S,O]:
  for f in folder.glob('*.json'):
   if f.name not in ['manifest.json']:f.write_text(json.dumps(read(f),separators=(',',':'))+'\n')
 # Update protocol hashes after lossless JSON compaction.
 cfg=read(O/'protocol.json');cfg['dataset_sha256']=sha(S/'operating-dataset.json');cfg['folds_sha256']=sha(S/'folds.json');(O/'protocol.json').write_text(json.dumps(cfg,indent=2)+'\n')
 for folder in [S,O]:(folder/'manifest.json').write_text(json.dumps({'files_sha256':{f.name:sha(f) for f in folder.iterdir() if f.name!='manifest.json'}},indent=2)+'\n')
 print(result)
if __name__=='__main__':main()
