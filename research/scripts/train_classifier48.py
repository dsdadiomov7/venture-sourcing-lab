"""Nested, bounded traditional-classifier hyperparameter experiment."""
import time,platform
from pathlib import Path
import numpy as np
import sklearn
from sklearn.model_selection import StratifiedKFold
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score,ndcg_score
import train_development36 as b
import compare_customer_workflow36 as cw
R=b.ROOT;S=R/'outputs/classifier48_setup_2026-11-06';O=R/'outputs/classifier48_training_2026-11-06'
LABELS=cw.LABELS

def fit_predict(text,labels,tr,va,params,cfg):
 v=TfidfVectorizer(**cfg['fixed_vectorizer'],ngram_range=(1,params['ngram_max']));a=v.fit_transform(text[tr]);z=v.transform(text[va]);c=LogisticRegression(**cfg['fixed_classifier'],C=params['C'],class_weight=params['class_weight']).fit(a,labels[tr]);return c.predict_proba(z)[:,[list(c.classes_).index(k) for k in LABELS]]

def run():
 if O.exists():raise ValueError('Preserve first result.')
 started=time.perf_counter();cfg=b.read(S/'protocol.json')
 for path,h in cfg['input_sha256'].items():assert b.sha(R/path)==h,path
 rows=b.read(R/'outputs/development48_2026-11-06/dataset.json')['records'];folds=b.read(S/'folds.json')['assignments'];ids={r['review_id']:i for i,r in enumerate(rows)};assert len(rows)==len(ids)==len({r['group_id'] for r in rows})==48
 text=np.array([r['original_description'] for r in rows]);labels=np.array([r['applicability'] for r in rows]);y=np.array([LABELS.index(a) for a in labels]);gain=np.array([0,1,3])[y]
 preds=[];selection=[];splits=[];all_results=[]
 for seed in sorted({f['seed'] for f in folds}):
  scores={m:np.full((48,3),np.nan) for m in ['reference','nested_tuned']};within={m:[] for m in scores};within10={m:[] for m in scores}
  for f in [f for f in folds if f['seed']==seed]:
   tr=np.array([ids[i] for i in f['train_ids']]);va=np.array([ids[i] for i in f['validation_ids']]);assert not set(tr)&set(va) and set(tr)|set(va)==set(range(48))
   inner=list(StratifiedKFold(3,shuffle=True,random_state=20261107+seed+f['fold']).split(tr,y[tr]))
   for j,(it,iv) in enumerate(inner):
    assert not set(tr[it])&set(tr[iv]);assert not set(va)&(set(tr[it])|set(tr[iv]));splits.append(dict(seed=seed,fold=f['fold'],inner_fold=j,train_ids=[rows[i]['review_id'] for i in tr[it]],validation_ids=[rows[i]['review_id'] for i in tr[iv]]))
   options=[]
   for params in cfg['candidates']:
    prediction=np.full(len(tr),-1,dtype=int)
    for it,iv in inner:prediction[iv]=fit_predict(text,labels,tr[it],tr[iv],params,cfg).argmax(axis=1)
    assert np.all(prediction>=0);options.append(dict(candidate_id=params['id'],macro_f1=float(f1_score(y[tr],prediction,labels=[0,1,2],average='macro',zero_division=0)),predicted_classes=prediction.tolist()))
   best=max(options,key=lambda o:(o['macro_f1'],-o['candidate_id']));chosen=cfg['candidates'][best['candidate_id']]
   selection.append(dict(seed=seed,fold=f['fold'],train_ids=f['train_ids'],selected_candidate_id=chosen['id'],candidates=options))
   for method,params in [('reference',cfg['reference']),('nested_tuned',chosen)]:
    p=fit_predict(text,labels,tr,va,params,cfg);scores[method][va]=p;within[method].append(float(ndcg_score([gain[va]],[p@cw.GAINS],k=3)));within10[method].append(b.rank(y[va]>0,gain[va],p@cw.GAINS,10))
    for j,i in enumerate(va):
     preds.append(dict(seed=seed,fold=f['fold'],review_id=rows[i]['review_id'],method=method,probabilities=p[j].tolist(),predicted_label=LABELS[p[j].argmax()],ranking_score=float(p[j]@cw.GAINS)))
  for method,p in scores.items():
   assert np.isfinite(p).all();s=p@cw.GAINS;all_results.append(dict(seed=seed,method=method,**cw.classification(labels,np.array(LABELS)[p.argmax(axis=1)]),**b.rank(y>0,gain,s,10),**b.rank(y>0,gain,s,20),within_fold_ndcg_at_3=float(np.mean(within[method])),**{'within_fold_'+k:float(np.mean([x[k] for x in within10[method]])) for k in within10[method][0]}))
  print('Completed repeat',seed,flush=True)
 keys=['macro_precision','macro_recall','macro_f1','precision_at_10','recall_at_10','ndcg_at_10','precision_at_20','recall_at_20','ndcg_at_20','within_fold_ndcg_at_3','within_fold_precision_at_10','within_fold_recall_at_10','within_fold_ndcg_at_10']
 summary={m:{k:dict(mean=float(np.mean([r[k] for r in all_results if r['method']==m])),min=float(min(r[k] for r in all_results if r['method']==m)),max=float(max(r[k] for r in all_results if r['method']==m))) for k in keys} for m in scores}
 O.mkdir();b.save(O/'metrics.json',dict(summary=summary,repetitions=all_results));b.save(O/'predictions.json',dict(class_order=LABELS,records=preds));b.save(O/'selection.json',dict(records=selection));b.save(O/'inner_splits.json',dict(records=splits));b.save(O/'provenance.json',dict(input_sha256=cfg['input_sha256'],protocol_sha256=b.sha(S/'protocol.json'),script_sha256=b.sha(Path(__file__)),python=platform.python_version(),sklearn=sklearn.__version__,elapsed_seconds=time.perf_counter()-started,reference_retrained_on_48=True,outer_labels_used_to_select_parameters=False,test_sets_used=False,deployed=False))
 md='# Nested classifier tuning\n\n12 fixed candidates: regularization C=0.1/1/10, unigrams vs unigrams+bigrams, balanced vs unweighted classes. Each outer split selects using three-fold inner macro F1, then refits and scores its 12 excluded companies. Same 48 development companies and 40 outer folds.\n\n| Approach | Macro F1 | P@10 | NDCG@10 | Within-fold NDCG@3 |\n|---|---:|---:|---:|---:|\n'
 for m,s in summary.items():md+='| '+m+' | '+' | '.join(f"{100*s[k]['mean']:.1f}%" for k in ['macro_f1','precision_at_10','ndcg_at_10','within_fold_ndcg_at_3'])+' |\n'
 md+='\nMacro F1 evaluates three classes and is not comparable with earlier binary F1. Ranking uses expected gains High=3/Medium=1/Low=0. P@K combines High/Medium. K=10/20 pooled rankings mix fold-specific models; within-fold top-three is separately reported. Repeats are dependent, ranges are not confidence intervals, and model design followed prior inspection of this development sample. No historical test sets were scored; no claims of population improvement or deployment readiness. No source/label changes, feature-engineering revision, threshold search or encoder fine-tuning occurred. Within-fold top-10 measures score 12 candidates using a single model; pooled top-20 remains secondary. Do not interpret differences from the 36-company dataset as controlled improvement.\n'
 (O/'README.md').write_text(md);b.save(O/'manifest.json',{'files_sha256':{p.name:b.sha(p) for p in O.iterdir()}});print(md)
if __name__=='__main__':run()
