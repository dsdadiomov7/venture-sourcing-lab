"""One fixed pairwise ranking experiment; no selection using outer validation labels."""
import platform,re,time
from pathlib import Path
import numpy as np
import sklearn
from scipy.sparse import vstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import train_development36 as b
R=b.ROOT;S=R/'outputs/ranking48_setup_2026-11-06';O=R/'outputs/ranking48_comparison_2026-11-06'

def fit_rank(text,g,tr,va,cfg):
 v=TfidfVectorizer(**{**cfg['vectorizer'],'ngram_range':tuple(cfg['vectorizer']['ngram_range'])})
 x=v.fit_transform(text[tr]);z=v.transform(text[va]);hi=[];lo=[];weights=[]
 for i in range(len(tr)):
  for j in range(i):
   if g[tr[i]]==g[tr[j]]:continue
   h,l=(i,j) if g[tr[i]]>g[tr[j]] else (j,i)
   hi.append(h);lo.append(l);weights.append(g[tr[h]]-g[tr[l]])
 d=x[hi]-x[lo];w=np.array(weights,dtype=float);w/=w.mean()
 c=LogisticRegression(**cfg['ranker']).fit(vstack([d,-d]),np.r_[np.ones(len(hi)),np.zeros(len(hi))],sample_weight=np.r_[w,w])
 return c.decision_function(z),len(hi)

def audit(rows,pred):
 out=[]
 for row in rows:
  stats=[]
  for seed in sorted({p['seed'] for p in pred}):
   p=[p for p in pred if p['seed']==seed and p['method']=='nested_tuned'];s=round(next(p['ranking_score'] for p in p if p['review_id']==row['review_id']),12);scores=np.round([q['ranking_score'] for q in p],12);above=int(sum(scores>s));tied=int(sum(scores==s));stats.append((1+above+(tied-1)/2,max(0,min(tied,10-above))/tied))
  out.append(dict(review_id=row['review_id'],company=row['company'],label=row['applicability'],mean_pooled_rank=float(np.mean([s[0] for s in stats])),expected_top10_appearances=float(sum(s[1] for s in stats)),description=row['original_description']))
 return sorted(out,key=lambda x:x['mean_pooled_rank'])

def run():
 if O.exists():raise ValueError('Preserve first run; choose a new version.')
 start=time.perf_counter();cfg=b.read(S/'protocol.json')
 for path,h in cfg['input_sha256'].items():assert b.sha(R/path)==h,path
 rows=b.read(R/cfg['dataset'])['records'];folds=b.read(R/cfg['folds'])['assignments'];old=b.read(R/cfg['classifier_predictions'])['records'];ids={r['review_id']:i for i,r in enumerate(rows)}
 assert len(ids)==len({r['group_id'] for r in rows})==48
 text=np.array([r['original_description'] for r in rows]);g=np.array([{'Low':0,'Medium':1,'High':3}[r['applicability']] for r in rows]);kw=b.read(R/cfg['keyword_config'])['keyword_v0_5'];ks=[]
 for t in text:
  t=' '+re.sub('[^a-z0-9]+',' ',t.lower()).strip()+' ';ks.append(sum(w for group in ['positive_terms','negative_terms'] for phrase,w in kw[group].items() if ' '+phrase+' ' in t))
 ks=np.array(ks,dtype=float);methods=['reference','nested_tuned','keywords','pairwise'];pred=[];fold_metrics=[];repeat=[];fit_log=[]
 previous={(p['seed'],p['fold'],p['method'],p['review_id']):p for p in old}
 for seed in sorted({f['seed'] for f in folds}):
  pooled={m:np.full(48,np.nan) for m in methods};visits=[]
  for f in [f for f in folds if f['seed']==seed]:
   tr=np.array([ids[i] for i in f['train_ids']]);va=np.array([ids[i] for i in f['validation_ids']]);assert len(tr)==36 and len(va)==12 and not set(tr)&set(va);visits.extend(va)
   rs,n=fit_rank(text,g,tr,va,cfg);fit_log.append(dict(seed=seed,fold=f['fold'],unequal_label_pairs=n,directed_training_rows=2*n))
   scores={'pairwise':rs,'keywords':ks[va]}
   for m in ['reference','nested_tuned']:scores[m]=np.array([previous[(seed,f['fold'],m,rows[i]['review_id'])]['ranking_score'] for i in va])
   for m,s in scores.items():
    pooled[m][va]=s;fm=dict(seed=seed,fold=f['fold'],method=m)
    for k in [3,5,10]:fm.update(b.rank(g[va]>0,g[va],s,k))
    fold_metrics.append(fm)
    for i,z in zip(va,s):pred.append(dict(seed=seed,fold=f['fold'],method=m,review_id=rows[i]['review_id'],score=float(z)))
  assert sorted(visits)==list(range(48))
  for m,s in pooled.items():
   assert np.isfinite(s).all();q=dict(seed=seed,method=m)
   for k in [10,20]:q.update({'pooled_'+key:val for key,val in b.rank(g>0,g,s,k).items()})
   fs=[f for f in fold_metrics if f['seed']==seed and f['method']==m]
   for key in fs[0]:
    if key not in ['seed','fold','method']:q['within_fold_'+key]=float(np.mean([f[key] for f in fs]))
   repeat.append(q)
  print('Finished repeat',seed,flush=True)
 summary={m:{k:dict(mean=float(np.mean([x[k] for x in repeat if x['method']==m])),min=float(min(x[k] for x in repeat if x['method']==m)),max=float(max(x[k] for x in repeat if x['method']==m))) for k in repeat[0] if k not in ['seed','method']} for m in methods}
 O.mkdir();b.save(O/'metrics.json',dict(summary=summary,repetitions=repeat,fold_metrics=fold_metrics));b.save(O/'predictions.json',dict(records=pred));b.save(O/'error_audit.json',dict(basis='Prior nested classifier; pooled ranks mix fold-specific models; descriptive only.',records=audit(rows,old)));b.save(O/'provenance.json',dict(protocol_sha256=b.sha(S/'protocol.json'),script_sha256=b.sha(Path(__file__)),input_sha256=cfg['input_sha256'],python=platform.python_version(),sklearn=sklearn.__version__,elapsed_seconds=time.perf_counter()-start,fit_log=fit_log,test_sets_used=False,notes_used=False,deployed=False))
 print(summary)
if __name__=='__main__':run()
