"""Recompute metrics and check feature evidence and baseline reproducibility."""
import numpy as np
from sklearn.metrics import f1_score,ndcg_score,confusion_matrix
import compare_customer_workflow36 as c
import train_development36 as b

def run():
 cfg=b.read(c.S/'protocol.json');rows=b.read(c.R/'outputs/development36_2026-10-19/dataset.json')['records'];by={r['review_id']:r for r in rows};p=b.read(c.O/'predictions.json')['records'];metrics=b.read(c.O/'metrics.json');old={(r['seed'],r['review_id']):r for r in b.read(b.OUT/'predictions.json')['records']}
 assert len(p)==1080
 for r in metrics['repetitions']:
  pp=[x for x in p if x['seed']==r['seed'] and x['method']==r['method']];assert len({x['review_id'] for x in pp})==36
  y=[by[x['review_id']]['applicability'] for x in pp];pred=[x['predicted_label'] for x in pp];s=np.array([x['ranking_score'] for x in pp]);g=np.array([{'Low':0,'Medium':1,'High':3}[k] for k in y]);relevant=g>0
  assert abs(r['macro_f1']-f1_score(y,pred,labels=c.LABELS,average='macro',zero_division=0))<1e-12
  assert r['confusion_matrix']==confusion_matrix(y,pred,labels=c.LABELS).tolist()
  for k in [10,20]:
   assert abs(r[f'ndcg_at_{k}']-ndcg_score([g],[s],k=k))<1e-10
   # Expected credit at the cutoff handles tied feature-only scores.
   rounded=np.round(s,12);cutoff=np.sort(rounded)[-k];above=rounded>cutoff;tied=rounded==cutoff
   hits=float(sum(relevant[above]))+(k-int(sum(above)))*float(relevant[tied].mean())
   assert abs(r[f'precision_at_{k}']-hits/k)<1e-12
   assert abs(r[f'recall_at_{k}']-hits/sum(relevant))<1e-12
 for x in p:
  pr=np.array(x['probabilities']);assert np.allclose(pr.sum(),1);assert c.LABELS[pr.argmax()]==x['predicted_label'];assert abs(pr@c.GAINS-x['ranking_score'])<1e-12
  if x['method']=='text_only':assert abs(x['ranking_score']-old[(x['seed'],x['review_id'])]['methods']['original_graded']['score'])<1e-10
 for r in b.read(c.O/'feature_evidence.json')['records']:
  f,e=c.extract(by[r['review_id']]['structured_description'],cfg);assert f==r['features'] and e==r['evidence']
  for terms in e.values():
   for term in terms:assert term in by[r['review_id']]['structured_description']
 for name,h in b.read(c.O/'manifest.json')['files_sha256'].items():assert b.sha(c.O/name)==h
 result=dict(status='passed',prediction_rows=1080,method_repetitions=30,text_baseline_scores_reproduced=360,feature_records_reproduced=36,metrics_recomputed=['three_class_macro_f1','confusion_matrix','precision_recall_ndcg_at_10_20'],test_sets_used=False)
 b.save(c.O/'verification.json',result);print(result)
if __name__=='__main__':run()
