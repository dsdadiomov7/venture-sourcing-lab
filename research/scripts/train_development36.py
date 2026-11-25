"""Fixed 36-company development experiment. Offline; refuses output replacement."""
import json, hashlib, platform, re
from pathlib import Path
import numpy as np
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_score, recall_score, f1_score, confusion_matrix, ndcg_score
ROOT=Path(__file__).resolve().parents[1]
SETUP=ROOT/'outputs/development36_setup_2026-10-21'
OUT=ROOT/'outputs/development36_training_2026-10-21'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,allow_nan=False,separators=(',',':'))+'\n')
def rank(y,g,s,k):
 s=np.round(s,12); left=k;hits=0.
 for v in sorted(set(s),reverse=True):
  m=s==v;take=min(left,int(m.sum()));hits+=take*float(y[m].mean());left-=take
  if not left:break
 return {f'precision_at_{k}':hits/k,f'recall_at_{k}':hits/float(sum(y)) if sum(y) else 0.,f'ndcg_at_{k}':float(ndcg_score([g],[s],k=k)) if sum(g) else 0.}
def metrics(y,g,s,p):
 return dict(precision=float(precision_score(y,p,zero_division=0)),recall=float(recall_score(y,p,zero_division=0)),f1=float(f1_score(y,p,zero_division=0)),confusion_matrix=confusion_matrix(y,p,labels=[0,1]).tolist(),**rank(y,g,s,5),**rank(y,g,s,10))
def fit(rows,indices,method,cfg):
 rep,kind=method.split('_');v=TfidfVectorizer(**{**cfg['vectorizer'],'ngram_range':tuple(cfg['vectorizer']['ngram_range'])})
 x=v.fit_transform([rows[i][rep+'_description'] for i in indices]);labels=[rows[i]['applicability'] for i in indices]
 target=[int(a!='Low') for a in labels] if kind=='binary' else labels
 c=LogisticRegression(**cfg[kind+'_classifier']).fit(x,target)
 return v,c

def score(rows,indices,method,v,c):
 rep,kind=method.split('_');p=c.predict_proba(v.transform([rows[i][rep+'_description'] for i in indices]))
 if kind=='binary':return p[:,1],p[:,1]>=.5
 by={a:i for i,a in enumerate(c.classes_)}
 return p[:,by['Medium']]+3*p[:,by['High']],p[:,by['Medium']]+p[:,by['High']]>=.5

def run():
 if OUT.exists():raise ValueError('Preserve existing output; use a new experiment version.')
 cfg=read(SETUP/'protocol.json');assert sha(ROOT/cfg['dataset'])==cfg['dataset_sha256'];assert sha(SETUP/'folds.json')==cfg['folds_sha256'];assert sha(ROOT/cfg['keyword_config'])==cfg['keyword_sha256']
 rows=read(ROOT/cfg['dataset'])['records'];folds=read(SETUP/'folds.json')['assignments'];ids=[r['review_id'] for r in rows];index={x:i for i,x in enumerate(ids)}
 assert len(rows)==len(index)==len({r['group_id'] for r in rows})==36
 seen=set()
 for r in rows:
  keys=set(map(tuple,r['identity_keys']));assert not seen&keys;seen.update(keys)
 y=np.array([int(r['applicability']!='Low') for r in rows]);g=np.array([cfg['grades'][r['applicability']] for r in rows]);assert sum(y)==21
 keyword=read(ROOT/cfg['keyword_config'])['keyword_v0_5'];ks=[]
 for r in rows:
  t=' '+re.sub('[^a-z0-9]+',' ',r['original_description'].lower()).strip()+' '
  ks.append(sum(w for group in ['positive_terms','negative_terms'] for phrase,w in keyword[group].items() if ' '+phrase+' ' in t))
 ks=np.array(ks,dtype=float);methods=cfg['methods'];results=[];pred=[]
 for seed in sorted({f['seed'] for f in folds}):
  scores={m:np.full(36,np.nan) for m in methods};decisions={m:np.zeros(36,dtype=bool) for m in methods};within={m:[] for m in methods};visits=[]
  for f in [f for f in folds if f['seed']==seed]:
   tr=[index[x] for x in f['train_ids']];va=[index[x] for x in f['validation_ids']];assert not set(tr)&set(va) and set(tr)|set(va)==set(range(36));assert len(va)==9;visits+=va
   for m in methods:
    if m=='keywords':s=ks[va];p=s>=keyword['threshold']
    elif m=='always_review':s=np.ones(len(va));p=s.astype(bool)
    else:
     v,c=fit(rows,tr,m,cfg);s,p=score(rows,va,m,v,c)
    scores[m][va]=s;decisions[m][va]=p;within[m].append(rank(y[va],g[va],s,3))
  assert sorted(visits)==list(range(36))
  result={'seed':seed,'methods':{}}
  for m in methods:
   assert np.isfinite(scores[m]).all()
   result['methods'][m]={**metrics(y,g,scores[m],decisions[m]),**{'within_fold_'+k:float(np.mean([z[k] for z in within[m]])) for k in within[m][0]}}
  results.append(result)
  for i,r in enumerate(rows):pred.append(dict(seed=seed,review_id=r['review_id'],label=r['applicability'],batch=r['batch'],methods={m:dict(score=float(scores[m][i]),predicted_relevant=bool(decisions[m][i])) for m in methods}))
 summary={m:{k:dict(mean=float(np.mean([x['methods'][m][k] for x in results])),min=float(min(x['methods'][m][k] for x in results)),max=float(max(x['methods'][m][k] for x in results))) for k in results[0]['methods'][m] if k!='confusion_matrix'} for m in methods}
 # Batch transfer is a sensitivity diagnostic, not a new test or tuning source.
 transfer=[]
 for held in ['D7','D8']:
  tr=[i for i,r in enumerate(rows) if r['batch']!=held];va=[i for i,r in enumerate(rows) if r['batch']==held]
  for m in methods[:4]:
   v,c=fit(rows,tr,m,cfg);s,p=score(rows,va,m,v,c);transfer.append(dict(validation_batch=held,train_n=len(tr),validation_n=len(va),method=m,metrics=metrics(y[va],g[va],s,p)))
 OUT.mkdir()
 save(OUT/'metrics.json',dict(n=36,status='development_only',summary=summary,repetitions=results,batch_transfer=transfer))
 save(OUT/'predictions.json',dict(records=pred))
 models={}
 for m in methods[:4]:
  v,c=fit(rows,list(range(36)),m,cfg)
  models[m]=dict(training_n=36,vectorizer=cfg['vectorizer'],vocabulary={k:int(z) for k,z in v.vocabulary_.items()},idf=v.idf_.tolist(),classes=c.classes_.tolist(),coefficients=c.coef_.tolist(),intercept=c.intercept_.tolist(),classifier=cfg[m.split('_')[1]+'_classifier'])
 save(OUT/'models.json',dict(status='development_candidates_not_deployed',models=models))
 save(OUT/'provenance.json',dict(dataset_sha256=cfg['dataset_sha256'],protocol_sha256=sha(SETUP/'protocol.json'),folds_sha256=cfg['folds_sha256'],script_sha256=sha(Path(__file__)),python=platform.python_version(),sklearn=sklearn.__version__,test_sets_used=False,hyperparameter_search=False,reviewer_notes_used=False,preprocessing_fit_within_fold=True))
 cols=['precision','recall','f1','precision_at_5','ndcg_at_5','within_fold_ndcg_at_3']
 md='# Expanded development training results\n\n36 distinct companies: 10 High, 11 Medium, 15 Low. One reviewer; 10 repeated four-fold partitions, 27 training and 9 validation companies per fold. These repeats do not create independent examples.\n\n| Method | Precision | Recall | F1 | P@5 | NDCG@5 | Within-fold NDCG@3 |\n|---|---:|---:|---:|---:|---:|---:|\n'
 for m in methods:md+='| '+m+' | '+' | '.join(f"{100*summary[m][k]['mean']:.1f}%" for k in cols)+' |\n'
 md+='\nPrimary ranking comparison is within-fold NDCG@3, where candidates are scored by one model. Pooled P@5/NDCG@5 mix fold-specific models and are secondary. Gains are High=3, Medium=1, Low=0. Ties receive expected credit. Binary relevance combines High and Medium. Precision is reported as zero when no positives are predicted.\n\nAll four learned models were fitted again on all 36 rows and exported as development candidates in models.json. These full-data fits are not the source of reported validation scores. Original binary remains the reference; no automatic winner selection, tuning, deployment, or new independent test occurred. MiniLM and Qwen were not rerun.\n\nInterpretation limits: small selected sample, single reviewer, description-style differences between D7 and D8. Batch-transfer diagnostics are saved in metrics.json. Ranges across repeated splits are sensitivity ranges, not confidence intervals. Do not compare these numbers with the prior 24-company experiment as a controlled improvement claim. F1/U5/H8 were not used for training or scored. H8 was previously inspected and cannot validate a revised model independently.\n'
 (OUT/'README.md').write_text(md)
 save(OUT/'manifest.json',{'files_sha256':{p.name:sha(p) for p in OUT.iterdir()}})
 print(md)
if __name__=='__main__':run()
