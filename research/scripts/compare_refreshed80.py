"""Fixed paired description experiment; no historical test reads or tuning."""
import json, hashlib
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix,hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score,ndcg_score,precision_score,recall_score
from compare_operating68 import features
R=Path(__file__).resolve().parents[1]
O=R/'outputs/refreshed80_comparison_2026-11-16'
CL=['Low','Medium','High']
INPUTS={
'old':'outputs/evidence80_v2_2026-11-16/model-inputs.json',
'refreshed':'outputs/evidence80_v3_2026-11-16/model-inputs.json',
'targets':'outputs/evidence80_v3_2026-11-16/targets-revised.json',
'folds':'outputs/d13_setup_2026-11-11/folds.json'}
def read(p):return json.loads(p.read_text())
def save(name,obj):(O/name).write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')
def measure(records):
 out=[];ranks=[]
 for version in ['old','refreshed']:
  for method in ['baseline','quarter_indicators']:
   for seed in sorted({r['seed'] for r in records}):
    rr=[r for r in records if (r['version'],r['method'],r['seed'])==(version,method,seed)]
    assert len(rr)==80 and len({r['review_id'] for r in rr})==80
    y=np.array([r['actual'] for r in rr]);p=np.array([r['predicted'] for r in rr])
    fm=[]
    for fold in range(4):
     ff=[r for r in rr if r['fold']==fold];assert len(ff)==20
     g=np.array([CL.index(r['actual']) for r in ff]);g=np.array([0,1,3])[g]
     s=np.round(np.array([r['probabilities'] for r in ff])@np.array([0,1,3]),12)
     left=10;hits=0.
     for val in sorted(set(s),reverse=True):
      mask=s==val;take=min(left,int(mask.sum()));hits+=take*float((g[mask]>0).mean());left-=take
      if not left:break
     m=dict(version=version,method=method,seed=seed,fold=fold,precision_at_10=hits/10,ndcg_at_10=float(ndcg_score([g],[s],k=10)))
     fm.append(m);ranks.append(m)
    out.append(dict(version=version,method=method,seed=seed,macro_f1=float(f1_score(y,p,labels=CL,average='macro',zero_division=0)),precision=float(precision_score(y!='Low',p!='Low',zero_division=0)),recall=float(recall_score(y!='Low',p!='Low',zero_division=0)),**{k:float(np.mean([m[k] for m in fm])) for k in ['precision_at_10','ndcg_at_10']}))
 keys=['macro_f1','precision','recall','precision_at_10','ndcg_at_10']
 summary=[dict(version=v,method=m,**{k:float(np.mean([r[k] for r in out if r['version']==v and r['method']==m])) for k in keys}) for v in ['old','refreshed'] for m in ['baseline','quarter_indicators']]
 paired=[]
 for method in ['baseline','quarter_indicators']:
  deltas=[]
  for seed in sorted({r['seed'] for r in out}):
   a=next(r for r in out if (r['version'],r['method'],r['seed'])==('old',method,seed));b=next(r for r in out if (r['version'],r['method'],r['seed'])==('refreshed',method,seed))
   deltas.append(dict(seed=seed,**{k:b[k]-a[k] for k in keys}))
  paired.append(dict(method=method,per_seed=deltas,summary={k:dict(mean=float(np.mean([r[k] for r in deltas])),min=min(r[k] for r in deltas),max=max(r[k] for r in deltas)) for k in keys}))
 return dict(summary=summary,per_seed=out,within_fold_ranking=ranks,paired_differences=paired)
def main():
 if O.exists():raise RuntimeError('Preserve first run: output already exists')
 data={k:read(R/p) for k,p in INPUTS.items()}
 targets={r['review_id']:r for r in data['targets']['records']}
 versions={k:{r['review_id']:r for r in data[k]['records']} for k in ['old','refreshed']}
 ids=sorted(targets);assert len(ids)==80
 assert all(set(v)==set(ids) for v in versions.values())
 assert all(versions['old'][i]['group_id']==versions['refreshed'][i]['group_id'] for i in ids)
 folds=data['folds']['assignments'];assert len(folds)==20
 classifier=dict(C=1,class_weight='balanced',solver='lbfgs',max_iter=2000,random_state=20261021)
 vectorizer=dict(stop_words='english',strip_accents='unicode',sublinear_tf=True,ngram_range=(1,2))
 O.mkdir()
 save('protocol.json',dict(input_sha256={k:hashlib.sha256((R/p).read_bytes()).hexdigest() for k,p in INPUTS.items()},input_paths=INPUTS,script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),indicator_script_sha256=hashlib.sha256((R/'scripts/compare_operating68.py').read_bytes()).hexdigest(),classifier=classifier,vectorizer=vectorizer,indicator_weight=.25,fit_count=80,target='capability_fit; identical revised labels in both arms',ranking='Within-fold top 10; expected ties; P(Medium)+3P(High); gains 0,1,3; scores rounded 12 decimals',limitations=['Development only; not independent testing','Descriptions manually refreshed after error analysis; not blinded','Repeated folds are dependent','No strategic-priority training','No historical test inputs read','No deployment or hyperparameter tuning'],decision='Report paired effects for both fixed models; no automatic promotion'))
 y=np.array([targets[i]['capability_fit'] for i in ids]);index={i:n for n,i in enumerate(ids)};preds=[]
 for version,rows in versions.items():
  texts=np.array([rows[i].get('text',rows[i].get('evidence_description')) for i in ids]);feat=np.array([features(t) for t in texts])
  for method in ['baseline','quarter_indicators']:
   for f in folds:
    tr=np.array([index[i] for i in f['train_ids']]);va=np.array([index[i] for i in f['validation_ids']])
    assert len(tr)==60 and len(va)==20 and not set(tr)&set(va)
    assert not {rows[ids[i]]['group_id'] for i in tr}&{rows[ids[i]]['group_id'] for i in va}
    v=TfidfVectorizer(**vectorizer);a=v.fit_transform(texts[tr]);z=v.transform(texts[va])
    if method=='quarter_indicators':a=hstack([a,csr_matrix(.25*feat[tr])]);z=hstack([z,csr_matrix(.25*feat[va])])
    c=LogisticRegression(**classifier).fit(a,y[tr]);q=c.predict_proba(z)[:,[list(c.classes_).index(k) for k in CL]]
    assert np.isfinite(q).all() and np.allclose(q.sum(1),1)
    for i,prob in zip(va,q):preds.append(dict(version=version,method=method,seed=f['seed'],fold=f['fold'],review_id=ids[i],actual=str(y[i]),predicted=CL[int(prob.argmax())],probabilities=prob.tolist()))
 assert len(preds)==1600
 save('predictions.json',dict(class_order=CL,records=preds))
 metrics=measure(read(O/'predictions.json')['records']);save('metrics.json',metrics)
 print(json.dumps(metrics['summary'],indent=2))
if __name__=='__main__':main()

