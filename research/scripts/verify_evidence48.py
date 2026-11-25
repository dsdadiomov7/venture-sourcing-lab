"""Recompute metrics independently and refit all revised-text models."""
import re
from pathlib import Path
import numpy as np
from scipy.sparse import vstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_recall_fscore_support,confusion_matrix
import train_development36 as b
from verify_pairwise48 import metric
R=b.ROOT;O=R/'outputs/evidence48_comparison_2026-11-06';S=R/'outputs/evidence48_setup_2026-11-06'
def run():
 cfg=b.read(S/'protocol.json')
 for path,h in cfg['input_sha256'].items():assert b.sha(R/path)==h,path
 base=b.read(R/'outputs/development48_2026-11-06/dataset.json')['records'];rows=b.read(R/cfg['dataset'])['records'];src=b.read(R/'outputs/evidence48_2026-11-06/sources.json')['records'];assert len(rows)==len(src)==48
 for a,z,e in zip(base,rows,src):
  assert a=={k:v for k,v in z.items() if k!='evidence_description'};assert e['review_id']==a['review_id'] and e['sources']
  assert z['evidence_description']=='\n'.join(k.capitalize()+': '+e['factual_fields'][k].rstrip('.')+'.' for k in ['customer','product','workflow','market'])
 pred=b.read(O/'predictions.json')['records'];metrics=b.read(O/'metrics.json');folds=b.read(R/cfg['folds'])['assignments'];index={r['review_id']:i for i,r in enumerate(rows)};g=np.array([{'Low':0,'Medium':1,'High':3}[r['applicability']] for r in rows]);labels=np.array([r['applicability'] for r in rows]);lookup={(p['seed'],p['method'],p['review_id']):p for p in pred};assert len(lookup)==len(pred)==2880
 previous=b.read(R/'outputs/ranking48_comparison_2026-11-06/predictions.json')['records'];prev={(p['seed'],p['method'],p['review_id']):p for p in previous};kw=b.read(R/'config/unum_applicability_d7_v0_5.json')['keyword_v0_5'];cc=b.read(R/'outputs/classifier48_setup_2026-11-06/protocol.json');pc=b.read(R/'outputs/ranking48_setup_2026-11-06/protocol.json');order=['Low','Medium','High']
 for p in pred:
  if p['method'].startswith('original_'):
   m=p['method'].removeprefix('original_');m='reference' if m=='classifier' else m;assert np.isclose(p['score'],prev[(p['seed'],m,p['review_id'])]['score'],atol=1e-12)
  if p['method'].endswith('keywords'):
   field='original_description' if p['method'].startswith('original') else 'evidence_description';t=' '+re.sub('[^a-z0-9]+',' ',rows[index[p['review_id']]][field].lower()).strip()+' ';assert p['score']==sum(w for group in ['positive_terms','negative_terms'] for phrase,w in kw[group].items() if ' '+phrase+' ' in t)
 for f in folds:
  tr=[index[i] for i in f['train_ids']];va=[index[i] for i in f['validation_ids']];assert not set(tr)&set(va) and set(tr)|set(va)==set(range(48))
  v=TfidfVectorizer(**cc['fixed_vectorizer'],ngram_range=(1,2));x=v.fit_transform([rows[i]['evidence_description'] for i in tr]);z=v.transform([rows[i]['evidence_description'] for i in va]);c=LogisticRegression(**cc['fixed_classifier'],C=1.,class_weight='balanced').fit(x,labels[tr]);probs=c.predict_proba(z)[:,[list(c.classes_).index(k) for k in order]]
  dif=[];target=[];weights=[]
  for i in range(36):
   for j in range(36):
    if g[tr[i]]==g[tr[j]]:continue
    dif.append(x[i]-x[j]);target.append(int(g[tr[i]]>g[tr[j]]));weights.append(abs(g[tr[i]]-g[tr[j]]))
  w=np.array(weights,dtype=float);w/=w.mean();ranker=LogisticRegression(**pc['ranker']).fit(vstack(dif),target,sample_weight=w);scores=ranker.decision_function(z)
  for j,i in enumerate(va):
   rid=rows[i]['review_id'];p=lookup[(f['seed'],'evidence_classifier',rid)];assert np.allclose(p['probabilities'],probs[j],atol=1e-10);assert p['predicted_label']==order[int(probs[j].argmax())];assert np.isclose(p['score'],probs[j]@[0,1,3])
   assert np.isclose(lookup[(f['seed'],'evidence_pairwise',rid)]['score'],scores[j],atol=1e-7)
 for f in metrics['fold_metrics']:
  pp=[p for p in pred if p['seed']==f['seed'] and p['fold']==f['fold'] and p['method']==f['method']];assert len(pp)==12;gg=g[[index[p['review_id']] for p in pp]];ss=np.array([p['score'] for p in pp])
  for k in [3,5,10]:
   for key,val in metric(gg,ss,k).items():assert np.isclose(f[key+'_'+str(k)],val,atol=1e-12)
 for q in metrics['repetitions']:
  pp=[p for p in pred if p['seed']==q['seed'] and p['method']==q['method']];assert len(pp)==48;ii=[index[p['review_id']] for p in pp];gg=g[ii];ss=np.array([p['score'] for p in pp])
  for k in [10,20]:
   for key,val in metric(gg,ss,k).items():assert np.isclose(q['pooled_'+key+'_'+str(k)],val,atol=1e-12)
  ff=[f for f in metrics['fold_metrics'] if f['seed']==q['seed'] and f['method']==q['method']]
  for key in q:
   if key.startswith('within_fold_'):assert np.isclose(q[key],np.mean([f[key.removeprefix('within_fold_')] for f in ff]))
  if q['method'].endswith('classifier'):
   predicted=[p['predicted_label'] for p in pp];pr,rc,f1,_=precision_recall_fscore_support(labels[ii],predicted,labels=order,average='macro',zero_division=0)
   for key,val in [('macro_precision',pr),('macro_recall',rc),('macro_f1',f1)]:assert np.isclose(q[key],val)
 for m,vals in metrics['summary'].items():
  for key,stat in vals.items():
   z=[q[key] for q in metrics['repetitions'] if q['method']==m]
   for name,value in [('mean',np.mean(z)),('min',min(z)),('max',max(z))]:assert np.isclose(stat[name],value)
 result=dict(passed=True,labels_and_original_records_unchanged=True,source_records=48,predictor_serialization_checked=True,revised_classifier_refits=40,revised_pairwise_refits=40,original_scores_matched=True,predictions_checked=2880,fold_metric_sets=240,repeat_metric_sets=60,verifier_sha256=b.sha(Path(__file__)))
 b.save(O/'verification.json',result);print(result)
if __name__=='__main__':run()
