"""Fixed original-vs-evidence description comparison, preserving first result."""
import time,platform,re
from pathlib import Path
import numpy as np
import sklearn
import train_development36 as b
import train_classifier48 as cl
import compare_pairwise48 as pw
import compare_customer_workflow36 as cw
R=b.ROOT;S=R/'outputs/evidence48_setup_2026-11-06';O=R/'outputs/evidence48_comparison_2026-11-06'
def run():
 if O.exists():raise ValueError('Preserve first result.')
 cfg=b.read(S/'protocol.json')
 for path,h in cfg['input_sha256'].items():assert b.sha(R/path)==h,path
 rows=b.read(R/cfg['dataset'])['records'];folds=b.read(R/cfg['folds'])['assignments'];idx={r['review_id']:i for i,r in enumerate(rows)};labels=np.array([r['applicability'] for r in rows]);g=np.array([{'Low':0,'Medium':1,'High':3}[x] for x in labels]);cc=b.read(R/'outputs/classifier48_setup_2026-11-06/protocol.json');pc=b.read(R/'outputs/ranking48_setup_2026-11-06/protocol.json');kw=b.read(R/'config/unum_applicability_d7_v0_5.json')['keyword_v0_5'];start=time.perf_counter();pred=[];fm=[];reps=[]
 for seed in sorted({f['seed'] for f in folds}):
  for rep,field in [('original','original_description'),('evidence','evidence_description')]:
   text=np.array([r[field] for r in rows]);ss={k:np.full(48,np.nan) for k in ['classifier','pairwise','keywords']};classes=np.empty(48,dtype=object)
   ks=[]
   for t in text:
    t=' '+re.sub('[^a-z0-9]+',' ',t.lower()).strip()+' ';ks.append(sum(w for group in ['positive_terms','negative_terms'] for phrase,w in kw[group].items() if ' '+phrase+' ' in t))
   for f in [f for f in folds if f['seed']==seed]:
    tr=np.array([idx[i] for i in f['train_ids']]);va=np.array([idx[i] for i in f['validation_ids']]);assert len(tr)==36 and len(va)==12 and not set(tr)&set(va)
    prob=cl.fit_predict(text,labels,tr,va,cc['reference'],cc);c=np.array(cw.LABELS)[prob.argmax(axis=1)];classes[va]=c
    rank,_=pw.fit_rank(text,g,tr,va,pc)
    for method,s in [('classifier',prob@cw.GAINS),('pairwise',rank),('keywords',np.array(ks)[va])]:
     ss[method][va]=s;name=rep+'_'+method;ff=dict(seed=seed,fold=f['fold'],method=name)
     for k in [3,5,10]:ff.update(b.rank(g[va]>0,g[va],s,k))
     fm.append(ff)
     for j,i in enumerate(va):
      p=dict(seed=seed,fold=f['fold'],method=name,review_id=rows[i]['review_id'],score=float(s[j]))
      if method=='classifier':p.update(probabilities=prob[j].tolist(),predicted_label=str(c[j]))
      pred.append(p)
   for method,s in ss.items():
    assert np.isfinite(s).all();name=rep+'_'+method;q=dict(seed=seed,method=name)
    for k in [10,20]:q.update({'pooled_'+key:val for key,val in b.rank(g>0,g,s,k).items()})
    ff=[f for f in fm if f['seed']==seed and f['method']==name]
    for key in ff[0]:
     if key not in ['seed','fold','method']:q['within_fold_'+key]=float(np.mean([f[key] for f in ff]))
    if method=='classifier':q.update(cw.classification(labels,classes))
    reps.append(q)
  print('Finished',seed,flush=True)
 summary={}
 for method in sorted({x['method'] for x in reps}):
  rr=[x for x in reps if x['method']==method];summary[method]={k:dict(mean=float(np.mean([x[k] for x in rr])),min=float(min(x[k] for x in rr)),max=float(max(x[k] for x in rr))) for k in rr[0] if isinstance(rr[0][k],float)}
 O.mkdir();b.save(O/'metrics.json',dict(summary=summary,repetitions=reps,fold_metrics=fm));b.save(O/'predictions.json',dict(class_order=cw.LABELS,records=pred));b.save(O/'provenance.json',dict(protocol_sha256=b.sha(S/'protocol.json'),script_sha256=b.sha(Path(__file__)),input_sha256=cfg['input_sha256'],python=platform.python_version(),sklearn=sklearn.__version__,seconds=time.perf_counter()-start,parameter_search=False,test_sets_used=False,deployed=False))
 for method,x in summary.items():print(method,{k:round(v['mean'],4) for k,v in x.items() if k in ['macro_f1','within_fold_ndcg_at_10','within_fold_ndcg_at_3','pooled_precision_at_10']})
if __name__=='__main__':run()
