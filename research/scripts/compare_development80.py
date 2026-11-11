"""Fixed D13 development comparison; never read historical tests or reviewer notes."""
import json,hashlib,re
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix,hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from compare_operating68 import features
from evaluate_h10 import binary,ranking
R=Path(__file__).resolve().parents[1];S=R/'outputs/d13_setup_2026-11-11';O=R/'outputs/development80_comparison_2026-11-11';CL=['Low','Medium','High'];GAIN={'Low':0,'Medium':1,'High':3}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def save(n,x):(O/n).write_text(json.dumps(x,indent=2,allow_nan=False,default=lambda v:v.item())+'\n')
def run():
 if O.exists():raise ValueError('Preserve first result')
 p=read(S/'protocol.json');rows=read(S/'dataset.json')['records'];folds=read(S/'folds.json')['assignments'];assert sha(S/'dataset.json')==p['dataset_sha256'] and sha(S/'folds.json')==p['folds_sha256'];assert sha(R/'scripts/compare_operating68.py')==p['prior_indicator_script_sha256']
 by={r['review_id']:i for i,r in enumerate(rows)};texts=np.array([r['evidence_description'] for r in rows]);y=np.array([r['applicability'] for r in rows]);assert len(rows)==80
 old=np.array([features(t) for t in texts]);work=np.array([[int(bool(re.search(pat,re.sub('[^a-z0-9]+',' ',t.lower())))) for pat in p['workflow_patterns'].values()] for t in texts]);preds=[];metrics=[];ranks=[]
 for seed in sorted({f['seed'] for f in folds}):
  for method in p['methods']:
   pp=np.full((80,3),np.nan)
   for f in [f for f in folds if f['seed']==seed]:
    tr=np.array([by[k] for k in f['train_ids']]);va=np.array([by[k] for k in f['validation_ids']]);assert len(tr)==60 and len(va)==20 and not set(tr)&set(va)
    assert not {rows[i]['group_id'] for i in tr}&{rows[i]['group_id'] for i in va}
    v=TfidfVectorizer(**{**p['vectorizer'],'ngram_range':tuple(p['vectorizer']['ngram_range'])});a=v.fit_transform(texts[tr]);z=v.transform(texts[va])
    if method!='baseline':
     extra=old if method=='quarter_indicators' else work;a=hstack([a,csr_matrix(.25*extra[tr])]);z=hstack([z,csr_matrix(.25*extra[va])])
    c=LogisticRegression(**p['classifier']).fit(a,y[tr]);q=c.predict_proba(z)[:,[list(c.classes_).index(k) for k in CL]];pp[va]=q
    ranks.append(dict(seed=seed,fold=f['fold'],method=method,**ranking([GAIN[a] for a in y[va]],q@np.array([0,1,3]),10)))
    for i,prob in zip(va,q):preds.append(dict(seed=seed,fold=f['fold'],method=method,review_id=rows[i]['review_id'],batch=rows[i]['batch'],actual=y[i],predicted=CL[int(prob.argmax())],probabilities=prob.tolist()))
   assert np.isfinite(pp).all() and np.allclose(pp.sum(1),1)
   pred=np.array(CL)[pp.argmax(1)]
   for subset,mask in [('all',np.ones(80,dtype=bool)),('prior68',np.array([r['batch']=='prior68' for r in rows])),('D13',np.array([r['batch']=='D13' for r in rows]))]:
    met=dict(seed=seed,method=method,subset=subset,n=int(mask.sum()),macro_f1=float(f1_score(y[mask],pred[mask],labels=CL,average='macro',zero_division=0)),accuracy=float((pred[mask]==y[mask]).mean()),**binary(y[mask]!='Low',pred[mask]!='Low'));metrics.append(met)
 summary=[]
 for method in p['methods']:
  mm=[m for m in metrics if m['method']==method and m['subset']=='all'];rk=[m for m in ranks if m['method']==method];summary.append(dict(method=method,**{k:float(np.mean([m[k] for m in mm])) for k in ['macro_f1','accuracy','precision','recall','f1']},precision_at_10=float(np.mean([m['precision'] for m in rk])),ndcg_at_10=float(np.mean([m['ndcg'] for m in rk]))))
 w=summary[2];advance=all(w[k]>s[k] for s in summary[:2] for k in ['macro_f1','ndcg_at_10']);O.mkdir();save('predictions.json',dict(class_order=CL,records=preds));save('metrics.json',dict(summary=summary,per_seed=metrics,within_fold_ranking=ranks));save('decision.json',dict(advance_to_future_test=advance,rule=p['decision'],independent_test=False,deployed=False,hyperparameter_search=False,labels_modified=False,training_companies=80,fit_count=60,setup_commit='f87c281d592e0292448841c8bd92fd75b5d636b5',input_sha256={str(x.relative_to(R)):sha(x) for x in [S/'protocol.json',S/'dataset.json',S/'folds.json',Path(__file__),R/'scripts/compare_operating68.py',R/'scripts/evaluate_h10.py']}));print(json.dumps(summary,indent=2));print('Advance:',advance)
if __name__=='__main__':run()
