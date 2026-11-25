"""Offline four-way D7 development comparison; never scores H8 or overwrites runs."""
import argparse,hashlib,json,os,platform,zipfile,html
from pathlib import Path
from datetime import datetime,timezone
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_score,recall_score,f1_score,confusion_matrix,ndcg_score
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def save(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def checkpoint(explicit,expected):
 candidates=[explicit] if explicit else [Path.home()/'.cache/venture-sourcing-models/minilm']
 if not explicit:
  hub=Path.home()/'.cache/huggingface/hub/models--sentence-transformers--all-MiniLM-L6-v2/snapshots'
  if hub.is_dir():candidates+=list(hub.iterdir())
 for p in candidates:
  p=Path(p).expanduser()
  if p.is_dir() and all((p/n).is_file() and sha(p/n)==h for n,h in expected.items()):return p
 raise ValueError('Original MiniLM files not found or hashes differ. Use --model /path/to/original/minilm. Nothing was downloaded.')
def ranking(y,g,s,k):
 k=min(k,len(y));left=k;hits=0.
 for v in sorted(set(np.round(s,12)),reverse=True):
  mask=np.round(s,12)==v;n=int(mask.sum());take=min(n,left);hits+=take*float(y[mask].mean());left-=take
  if not left:break
 return {f'precision_at_{k}':hits/k,f'recall_at_{k}':hits/sum(y) if sum(y) else 0.,f'ndcg_at_{k}':float(ndcg_score([g],[s],k=k)) if sum(g) else 0.}
def metrics(y,g,s,p):
 x={'precision':float(precision_score(y,p,zero_division=0)),'recall':float(recall_score(y,p,zero_division=0)),'f1':float(f1_score(y,p,zero_division=0)),'confusion_matrix':confusion_matrix(y,p,labels=[0,1]).tolist()}
 for k in [5,10]:x.update(ranking(y,g,s,k))
 return x
def run(a):
 cp=ROOT/'outputs/representation_setup_2026-10-19/config.json';cfg=read(cp)
 for p,h in cfg['sha256'].items():
  if sha(ROOT/p)!=h:raise ValueError('Frozen input differs: '+p)
 rows=read(ROOT/cfg['dataset'])['records'];folds=read(ROOT/cfg['folds'])['assignments'];ids=[r['review_id'] for r in rows];idx={v:i for i,v in enumerate(ids)}
 assert len(rows)==len(idx)==len({r['stable_company_id'] for r in rows})==24
 y=np.array([int(r['reviewer_applicability'] in ['High','Medium']) for r in rows]);g=np.array([{'High':3,'Medium':1,'Low':0}[r['reviewer_applicability']] for r in rows]);assert sum(y)==13
 texts={'original':np.array([r['original_description'] for r in rows]),'structured':np.array([r['model_input_text'] for r in rows])}
 # Validate all saved folds before model loading or fitting.
 for seed in cfg['seeds']:
  visits=[];subset=[f for f in folds if f['seed']==seed];assert len(subset)==4
  for f in subset:
   tr=set(f['train_ids']);te=set(f['validation_ids']);assert not tr&te and tr|te==set(ids);visits+=f['validation_ids']
  assert sorted(visits)==sorted(ids)
 out=a.output or ROOT/'outputs'/('representation_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
 if out.exists():raise ValueError('Output already exists; preserve first result.')
 vectors={};encoder_info=None
 if not a.tfidf_only:
  path=checkpoint(a.model,cfg['checkpoint_files_sha256']);os.environ['HF_HUB_OFFLINE']='1';os.environ['TRANSFORMERS_OFFLINE']='1'
  from sentence_transformers import SentenceTransformer
  import sentence_transformers,torch
  enc=SentenceTransformer(str(path),device='cpu',local_files_only=True,trust_remote_code=False)
  for key,t in texts.items():
   vectors[key]=enc.encode(t.tolist(),batch_size=8,normalize_embeddings=True,show_progress_bar=True,convert_to_numpy=True)
   assert vectors[key].shape==(24,384) and np.isfinite(vectors[key]).all()
  encoder_info={'checkpoint_files_sha256':cfg['checkpoint_files_sha256'],'sentence_transformers':sentence_transformers.__version__,'torch':torch.__version__,'max_seq_length':enc.max_seq_length,'embedding_dim':384}
 names=cfg['methods'][:2] if a.tfidf_only else cfg['methods'];results=[];predictions=[];fold_audit=[]
 for seed in cfg['seeds']:
  scores={n:np.full(24,np.nan) for n in names};within={n:[] for n in names}
  for f in [x for x in folds if x['seed']==seed]:
   train=np.array([idx[i] for i in f['train_ids']]);test=np.array([idx[i] for i in f['validation_ids']])
   for n in names:
    rep,method=n.split('_');vocab=None
    if method=='tfidf':
     v=TfidfVectorizer(**{**cfg['vectorizer'],'ngram_range':tuple(cfg['vectorizer']['ngram_range'])});xtrain=v.fit_transform(texts[rep][train]);xtest=v.transform(texts[rep][test]);vocab=len(v.vocabulary_)
    else:xtrain=vectors[rep][train];xtest=vectors[rep][test]
    clf=LogisticRegression(**cfg['classifier']).fit(xtrain,y[train]);s=clf.predict_proba(xtest)[:,1];scores[n][test]=s;within[n].append(ranking(y[test],g[test],s,3));fold_audit.append({'seed':seed,'fold':f['fold'],'method':n,'vocabulary_size':vocab,'train_ids':f['train_ids'],'validation_ids':f['validation_ids']})
  for n in names:assert np.isfinite(scores[n]).all()
  results.append({'seed':seed,'methods':{n:{**metrics(y,g,s,(s>=cfg['threshold']).astype(int)),'within_fold_top3_mean':{k:float(np.mean([v[k] for v in within[n]])) for k in within[n][0]}} for n,s in scores.items()}})
  for i,r in enumerate(rows):predictions.append({'seed':seed,'review_id':r['review_id'],'source_group':r['source_group'],'label':r['reviewer_applicability'],'methods':{n:{'score':float(s[i]),'predicted_relevant':bool(s[i]>=cfg['threshold'])} for n,s in scores.items()}})
 keys=['precision','recall','f1','precision_at_5','recall_at_5','ndcg_at_5','precision_at_10','recall_at_10','ndcg_at_10'];summary={n:{k:{'mean':float(np.mean([r['methods'][n][k] for r in results])),'min':float(min(r['methods'][n][k] for r in results)),'max':float(max(r['methods'][n][k] for r in results))} for k in keys} for n in names}
 out.mkdir(parents=True);save(out/'metrics.json',{'status':'partial_tfidf_only' if a.tfidf_only else 'complete_four_way_development','n':24,'summary':summary,'repetitions':results});save(out/'predictions.json',{'records':predictions});save(out/'folds.json',{'assignments':fold_audit})
 if vectors:save(out/'embeddings.json',{'ids':ids,'representations':{k:v.tolist() for k,v in vectors.items()}})
 save(out/'provenance.json',{'config_sha256':sha(cp),'input_sha256':cfg['sha256'],'script_sha256':sha(Path(__file__)),'encoder':encoder_info,'python':platform.python_version(),'test_sets_used':False,'training_n':24,'no_hyperparameter_or_threshold_search':True})
 headings=['Method','Precision','Recall','F1','P@5','R@5','NDCG@5'];ks=keys[:6];tab='<table><tr>'+''.join('<th>'+h+'</th>' for h in headings)+'</tr>'+''.join('<tr><td>'+n+'</td>'+''.join(f"<td>{100*summary[n][k]['mean']:.1f}%</td>" for k in ks)+'</tr>' for n in names)+'</table>'
 note='Partial: TF-IDF only; embeddings not run.' if a.tfidf_only else 'All four planned comparisons completed.'
 (out/'report.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>Representation comparison</title><style>body{font:16px/1.6 system-ui;max-width:1000px;margin:40px auto;padding:20px;color:#193c31}table{border-collapse:collapse;width:100%}td,th{padding:12px;border-bottom:1px solid #ddd;text-align:left}</style><h1>Does description structure help?</h1><p>'+note+'</p><p>24 development companies; 10 repeated four-fold partitions. These are mean scores, not an independent test.</p>'+tab+'<p>Same saved company-separated folds for every method. Vocabulary and classifiers fitted on training folds only. MiniLM, when present, is a frozen pretrained encoder. Labels, private notes, source and analyst taxonomy are excluded from inputs.</p><p>Structured text reorganizes existing facts and repeats some customer wording. Differences may reflect framing or weighting, not better evidence. This design followed H8 error inspection; H8 is not reused. Small, single-reviewer development data do not establish population improvement. Repeated splits do not create new examples.</p><p>Ranking handles ties with expected credit. Pooled scores mix fold-specific models; within-fold top-three metrics are saved separately. Min/max across splits describe sensitivity, not confidence intervals. No threshold tuning or deployment.</p></html>')
 save(out/'manifest.json',{'files_sha256':{p.name:sha(p) for p in out.iterdir()}})
 archive=out.with_suffix('.zip')
 if archive.exists():raise ValueError('Archive exists; refusing overwrite.')
 with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
  for p in out.iterdir():z.write(p,out.name+'/'+p.name)
 print('Upload this results file: '+str(archive));print(json.dumps(summary))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--model',type=Path);p.add_argument('--output',type=Path);p.add_argument('--tfidf-only',action='store_true');a=p.parse_args()
 try:run(a)
 except (ValueError,ImportError) as e:raise SystemExit('Cannot run comparison: '+str(e))
