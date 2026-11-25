"""Independent metric reconstruction and pairwise refit from saved split membership."""
import re
import numpy as np
from scipy.sparse import vstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import train_development36 as b
R=b.ROOT;O=R/'outputs/ranking48_comparison_2026-11-06';S=R/'outputs/ranking48_setup_2026-11-06'
def metric(g,s,k):
 s=np.round(s,12);order=np.argsort(-s);hits=dcg=0.;pos=0
 while pos<len(g):
  end=pos+1
  while end<len(g) and s[order[end]]==s[order[pos]]:end+=1
  n=max(0,min(end,k)-pos)
  if n:
   gg=g[order[pos:end]];hits+=n*np.mean(gg>0);dcg+=np.mean(gg)*sum(1/np.log2(np.arange(pos+2,pos+n+2)))
  pos=end
 ideal=sum(np.sort(g)[::-1][:k]/np.log2(np.arange(2,min(k,len(g))+2)))
 return dict(precision_at=hits/k,recall_at=hits/sum(g>0),ndcg_at=dcg/ideal)
def run():
 cfg=b.read(S/'protocol.json');prov=b.read(O/'provenance.json')
 assert b.sha(S/'protocol.json')==prov['protocol_sha256']
 for path,h in cfg['input_sha256'].items():assert b.sha(R/path)==h,path
 rows=b.read(R/cfg['dataset'])['records'];index={x['review_id']:i for i,x in enumerate(rows)};g=np.array([{'Low':0,'Medium':1,'High':3}[x['applicability']] for x in rows]);pred=b.read(O/'predictions.json')['records'];metrics=b.read(O/'metrics.json');folds=b.read(R/cfg['folds'])['assignments'];old=b.read(R/cfg['classifier_predictions'])['records'];old={(x['seed'],x['fold'],x['method'],x['review_id']):x['ranking_score'] for x in old}
 assert len(pred)==1920 and len({(p['seed'],p['method'],p['review_id']) for p in pred})==1920
 lookup={(p['seed'],p['method'],p['review_id']):p for p in pred};kw=b.read(R/cfg['keyword_config'])['keyword_v0_5']
 for f in folds:
  train=[index[i] for i in f['train_ids']];valid=[index[i] for i in f['validation_ids']];assert not set(train)&set(valid) and len(train)==36 and len(valid)==12
  v=TfidfVectorizer(**{**cfg['vectorizer'],'ngram_range':tuple(cfg['vectorizer']['ngram_range'])});x=v.fit_transform([rows[i]['original_description'] for i in train]);a=[];targets=[];weights=[]
  for i in range(36):
   for j in range(36):
    if g[train[i]]==g[train[j]]:continue
    a.append(x[i]-x[j]);targets.append(int(g[train[i]]>g[train[j]]));weights.append(abs(g[train[i]]-g[train[j]]))
  w=np.array(weights,dtype=float);w/=w.mean();c=LogisticRegression(**cfg['ranker']).fit(vstack(a),targets,sample_weight=w);scores=c.decision_function(v.transform([rows[i]['original_description'] for i in valid]))
  for i,s in zip(valid,scores):
   rid=rows[i]['review_id'];p=lookup[(f['seed'],'pairwise',rid)];assert p['fold']==f['fold'];assert np.isclose(s,p['score'],atol=1e-7)
   t=' '+re.sub('[^a-z0-9]+',' ',rows[i]['original_description'].lower()).strip()+' ';expected=sum(weight for group in ['positive_terms','negative_terms'] for phrase,weight in kw[group].items() if ' '+phrase+' ' in t)
   assert lookup[(f['seed'],'keywords',rid)]['score']==expected
   for m in ['reference','nested_tuned']:assert lookup[(f['seed'],m,rid)]['score']==old[(f['seed'],f['fold'],m,rid)]
 for f in metrics['fold_metrics']:
  pp=[p for p in pred if p['seed']==f['seed'] and p['fold']==f['fold'] and p['method']==f['method']];gg=g[[index[p['review_id']] for p in pp]];s=np.array([p['score'] for p in pp]);assert len(pp)==12
  for k in [3,5,10]:
   for key,val in metric(gg,s,k).items():assert np.isclose(f[key+'_'+str(k)],val,atol=1e-12)
 for q in metrics['repetitions']:
  pp=[p for p in pred if p['seed']==q['seed'] and p['method']==q['method']];gg=g[[index[p['review_id']] for p in pp]];s=np.array([p['score'] for p in pp]);assert len(pp)==48
  for k in [10,20]:
   for key,val in metric(gg,s,k).items():assert np.isclose(q['pooled_'+key+'_'+str(k)],val,atol=1e-12)
  ff=[f for f in metrics['fold_metrics'] if f['seed']==q['seed'] and f['method']==q['method']]
  for key in q:
   if key.startswith('within_fold_'):assert np.isclose(q[key],np.mean([f[key.removeprefix('within_fold_')] for f in ff]),atol=1e-12)
 for m,vals in metrics['summary'].items():
  for key,stat in vals.items():
   z=[q[key] for q in metrics['repetitions'] if q['method']==m]
   for name,value in [('mean',np.mean(z)),('min',min(z)),('max',max(z))]:assert np.isclose(stat[name],value,atol=1e-12)
 out=dict(passed=True,pairwise_models_independently_refitted=40,prediction_rows_checked=1920,fold_metric_sets_recomputed=160,repeat_metric_sets_recomputed=40,input_hashes_checked=True,keyword_scores_recomputed=True,original_classifier_scores_matched=True,verifier_sha256=b.sha(__file__ if hasattr(__file__,'read_bytes') else __import__('pathlib').Path(__file__)))
 b.save(O/'verification.json',out);print(out)
if __name__=='__main__':run()
