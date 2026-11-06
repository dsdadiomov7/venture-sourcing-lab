"""Verify saved tuning selection and held-out prediction metrics."""
import numpy as np
from sklearn.metrics import f1_score,ndcg_score,confusion_matrix
import train_classifier48 as t
import train_development36 as b

def run():
 cfg=b.read(t.S/'protocol.json');rows=b.read(t.R/'outputs/development48_2026-11-06/dataset.json')['records'];by={r['review_id']:r for r in rows};outer={(r['seed'],r['fold']):r for r in b.read(t.S/'folds.json')['assignments']};splits=b.read(t.O/'inner_splits.json')['records']
 for key,f in outer.items():
  visits=[]
  for s in [x for x in splits if (x['seed'],x['fold'])==key]:
   tr=set(s['train_ids']);va=set(s['validation_ids']);assert not tr&va;assert tr|va==set(f['train_ids']);assert not (tr|va)&set(f['validation_ids']);visits+=s['validation_ids']
  assert sorted(visits)==sorted(f['train_ids'])
 for r in b.read(t.O/'selection.json')['records']:
  assert r['train_ids']==outer[(r['seed'],r['fold'])]['train_ids'];y=[t.LABELS.index(by[i]['applicability']) for i in r['train_ids']]
  assert len(r['candidates'])==12
  for c in r['candidates']:assert abs(c['macro_f1']-f1_score(y,c['predicted_classes'],labels=[0,1,2],average='macro',zero_division=0))<1e-12
  assert r['selected_candidate_id']==max(r['candidates'],key=lambda c:(c['macro_f1'],-c['candidate_id']))['candidate_id']
 predictions=b.read(t.O/'predictions.json')['records'];assert len(predictions)==960
 for p in predictions:
  assert p['review_id'] in outer[(p['seed'],p['fold'])]['validation_ids'];v=np.array(p['probabilities']);assert np.all(v>=0) and np.allclose(sum(v),1);assert p['predicted_label']==t.LABELS[v.argmax()];assert abs(v@t.cw.GAINS-p['ranking_score'])<1e-12
 for r in b.read(t.O/'metrics.json')['repetitions']:
  pp=[p for p in predictions if p['seed']==r['seed'] and p['method']==r['method']];assert len({p['review_id'] for p in pp})==48
  y=[by[p['review_id']]['applicability'] for p in pp];pred=[p['predicted_label'] for p in pp];s=np.array([p['ranking_score'] for p in pp]);g=np.array([{'Low':0,'Medium':1,'High':3}[v] for v in y]);relevant=g>0
  assert abs(r['macro_f1']-f1_score(y,pred,labels=t.LABELS,average='macro',zero_division=0))<1e-12;assert r['confusion_matrix']==confusion_matrix(y,pred,labels=t.LABELS).tolist()
  for k in [10,20]:
   assert abs(r[f'ndcg_at_{k}']-ndcg_score([g],[s],k=k))<1e-10
   rounded=np.round(s,12);cutoff=np.sort(rounded)[-k];above=rounded>cutoff;tied=rounded==cutoff;hits=float(sum(relevant[above]))+(k-int(sum(above)))*float(relevant[tied].mean());assert abs(r[f'precision_at_{k}']-hits/k)<1e-12;assert abs(r[f'recall_at_{k}']-hits/sum(relevant))<1e-12
  fold_metrics=[]
  for f in [f for f in outer.values() if f['seed']==r['seed']]:
   ix=[i for i,p in enumerate(pp) if p['review_id'] in f['validation_ids']];assert len(ix)==12
   fold_metrics.append(ndcg_score([g[ix]],[s[ix]],k=10))
  assert abs(r['within_fold_ndcg_at_10']-np.mean(fold_metrics))<1e-10
 for name,h in b.read(t.O/'manifest.json')['files_sha256'].items():assert b.sha(t.O/name)==h
 result=dict(status='passed',inner_splits=120,candidate_scores_recomputed=480,parameter_choices_verified=40,outer_predictions=960,method_repetitions=20,test_sets_scored=False);b.save(t.O/'verification.json',result);print(result)
if __name__=='__main__':run()
