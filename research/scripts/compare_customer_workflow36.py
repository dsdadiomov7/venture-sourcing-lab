"""Fixed customer/workflow feature ablation. Offline and development only."""
import re,time,platform
from pathlib import Path
import numpy as np
import sklearn
from scipy.sparse import csr_matrix,hstack
from sklearn.preprocessing import normalize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import precision_recall_fscore_support,confusion_matrix,ndcg_score
import train_development36 as b
R=b.ROOT;S=R/'outputs/customer_workflow_setup_2026-11-06';O=R/'outputs/customer_workflow_comparison_2026-11-06'
LABELS=['Low','Medium','High'];GAINS=np.array([0,1,3])
def extract(text,cfg):
 fields=dict(re.findall(r'^(Product|Customer segment|Workflow):\s*(.*)$',text,re.M))
 customer=fields.get('Customer segment','');workflow=fields.get('Workflow','');values={};evidence={}
 for prefix,source,rules in [('customer',customer,cfg['customer_terms']),('workflow',workflow,cfg['workflow_terms'])]:
  for category,terms in rules.items():
   matches=[]
   for term in terms:
    matches.extend(m.group(0) for m in re.finditer(r'(?<!\w)'+re.escape(term)+r'(?!\w)',source,re.I))
   key=prefix+'_'+category;values[key]=int(bool(matches));evidence[key]=sorted(set(matches))
  values[prefix+'_unknown']=int(not source.strip() or source.strip().lower()=='unknown')
 for customer,workflow in cfg['interactions']:
  values['interaction_'+customer+'__'+workflow]=values['customer_'+customer]*values['workflow_'+workflow]
 return values,evidence

def classification(y,p):
 precision,recall,f1,support=precision_recall_fscore_support(y,p,labels=LABELS,zero_division=0)
 return dict(macro_precision=float(precision.mean()),macro_recall=float(recall.mean()),macro_f1=float(f1.mean()),class_scores={c:dict(precision=float(precision[i]),recall=float(recall[i]),f1=float(f1[i]),support=int(support[i])) for i,c in enumerate(LABELS)},confusion_matrix=confusion_matrix(y,p,labels=LABELS).tolist())

def run():
 if O.exists():raise ValueError('Preserve the first result.')
 start=time.perf_counter();cfg=b.read(S/'protocol.json')
 for path,h in cfg['input_sha256'].items():assert b.sha(R/path)==h,path
 rows=b.read(R/'outputs/development36_2026-10-19/dataset.json')['records'];folds=b.read(b.SETUP/'folds.json')['assignments'];idx={r['review_id']:i for i,r in enumerate(rows)}
 assert len(rows)==len(idx)==len({r['group_id'] for r in rows})==36
 features=[];ev=[]
 for r in rows:
  f,e=extract(r['structured_description'],cfg);features.append(f);ev.append(dict(review_id=r['review_id'],company=r['company'],source_url=r['description_source_url'],source_checked_on=r['description_checked_on'],features=f,evidence=e))
 names=list(features[0]);raw=np.array([[f[k] for k in names] for f in features],dtype=float);X=normalize(csr_matrix(raw));y=np.array([r['applicability'] for r in rows]);g=np.array([dict(zip(LABELS,GAINS))[v] for v in y]);binary=y!='Low'
 preds=[];results=[];times={m:0. for m in cfg['methods']}
 for seed in sorted({f['seed'] for f in folds}):
  probs={m:np.full((36,3),np.nan) for m in cfg['methods']};within={m:[] for m in cfg['methods']};visits=[]
  for f in [f for f in folds if f['seed']==seed]:
   tr=[idx[i] for i in f['train_ids']];va=[idx[i] for i in f['validation_ids']];assert not set(tr)&set(va);assert set(tr)|set(va)==set(range(36));visits+=va
   v=TfidfVectorizer(**{**cfg['vectorizer'],'ngram_range':tuple(cfg['vectorizer']['ngram_range'])});xt=v.fit_transform([rows[i]['original_description'] for i in tr]);xv=v.transform([rows[i]['original_description'] for i in va])
   for m in cfg['methods']:
    tic=time.perf_counter()
    if m=='text_only':a,z=xt,xv
    elif m=='features_only':a,z=X[tr],X[va]
    else:a,z=normalize(hstack([xt,X[tr]])),normalize(hstack([xv,X[va]]))
    clf=LogisticRegression(**cfg['classifier']).fit(a,y[tr]);p=clf.predict_proba(z)[:,[list(clf.classes_).index(k) for k in LABELS]];probs[m][va]=p
    within[m].append(float(ndcg_score([g[va]],[p@GAINS],k=3)));times[m]+=time.perf_counter()-tic
  assert sorted(visits)==list(range(36))
  for m,p in probs.items():
   assert np.isfinite(p).all() and np.allclose(p.sum(axis=1),1);prediction=np.array(LABELS)[p.argmax(axis=1)];score=p@GAINS
   results.append(dict(seed=seed,method=m,**classification(y,prediction),**b.rank(binary,g,score,10),**b.rank(binary,g,score,20),within_fold_ndcg_at_3=float(np.mean(within[m]))))
   for i,r in enumerate(rows):preds.append(dict(seed=seed,review_id=r['review_id'],method=m,probabilities=p[i].tolist(),predicted_label=str(prediction[i]),ranking_score=float(score[i])))
 keys=['macro_precision','macro_recall','macro_f1','precision_at_10','recall_at_10','ndcg_at_10','precision_at_20','recall_at_20','ndcg_at_20','within_fold_ndcg_at_3'];summary={m:{k:dict(mean=float(np.mean([r[k] for r in results if r['method']==m])),min=float(min(r[k] for r in results if r['method']==m)),max=float(max(r[k] for r in results if r['method']==m))) for k in keys} for m in cfg['methods']}
 O.mkdir();b.save(O/'metrics.json',dict(summary=summary,repetitions=results));b.save(O/'predictions.json',dict(class_order=LABELS,records=preds));b.save(O/'feature_evidence.json',dict(feature_names=names,records=ev));b.save(O/'provenance.json',dict(protocol_sha256=b.sha(S/'protocol.json'),script_sha256=b.sha(Path(__file__)),input_sha256=cfg['input_sha256'],python=platform.python_version(),sklearn=sklearn.__version__,elapsed_seconds=time.perf_counter()-start,classifier_fit_predict_seconds=times,runtime_note='Local diagnostic only; shared vectorization excluded from per-model times, not analyst time savings or controlled hardware benchmark.',test_sets_used=False,reviewer_notes_used=False,deployed=False))
 md='# Customer and workflow feature experiment\n\n36 development companies, one reviewer, 10 repeated four-fold splits. Three-class macro F1 is the primary measure, as specified in the proposal. Fixed models; no threshold or feature search.\n\n| Representation | Macro F1 | P@10 | NDCG@10 | P@20 | NDCG@20 | Within-fold NDCG@3 |\n|---|---:|---:|---:|---:|---:|---:|\n'
 for m,s in summary.items():md+='| '+m+' | '+' | '.join(f"{100*s[k]['mean']:.1f}%" for k in ['macro_f1','precision_at_10','ndcg_at_10','precision_at_20','ndcg_at_20','within_fold_ndcg_at_3'])+' |\n'
 md+='\nP@K and Recall@K combine High/Medium as relevant; NDCG gains are 3/1/0. Three-class predictions use argmax, not the previous binary 0.5 threshold. Macro F1 is not comparable to the earlier binary F1. Class-specific scores and confusion matrices are in metrics.json. All K=10/20 values pool out-of-fold scores from different models; the nine-company validation folds cannot support a within-fold top 10/20. These are development diagnostics, not the final ranking evaluation.\n\nFeature extraction reads only the stored Customer segment and Workflow fields and records matching spans. Categories are lexical proxies, not confirmed buyers or product capabilities. Missing customers remain unknown. No new company-specific rules, reviewer notes, strategic-priority flags, funding guesses or source refreshes were used. Feature rules were frozen before this run, but informed by prior development error analysis. Training vocabulary and classifiers never see their validation companies.\n\nNo new embedding/LLM experiment, independent final test, production model or deployment occurred. Repeats are dependent and ranges are not confidence intervals.\n'
 md+=f"\nCustomer field unknown in {int(raw[:,names.index('customer_unknown')].sum())}/36 records. Features: {len(names)} including {len(cfg['interactions'])} predefined customer/workflow interactions.\n"
 (O/'README.md').write_text(md);b.save(O/'manifest.json',{'files_sha256':{p.name:b.sha(p) for p in O.iterdir()}});print(md)
if __name__=='__main__':run()
