"""Development-only fixed feature ablation and uncertainty tradeoff; no test reads."""
import json, hashlib, re
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, ndcg_score
R=Path(__file__).resolve().parents[1]
O=R/'outputs/entity_uncertainty48_2026-11-09'
D=R/'outputs/evidence48_2026-11-06/dataset.json'
F=R/'outputs/classifier48_setup_2026-11-06/folds.json'
# Fixed, interpretable evidence indicators, not inferred labels or company identities.
PATTERNS={
'insurance_buyer':r'\b(insurers?|insurance carriers?|insurance companies|brokers?|brokerages?|tpas?|health plans)\b',
'benefits_market':r'\b(employee benefits|employer health benefits|health reimbursement|workplace benefits)\b',
'provider_buyer':r'\b(hospitals?|healthcare providers?|care teams|practices)\b',
'corporate_workflow':r'\b(recruiting|procurement|legal|data migration|workplace collaboration|business verification|identity|document|documents)\b',
'software_product':r'\b(software|platform|api|apis|automation|analytics|intelligence)\b',
'investment_vehicle':r'\b(investment entity|investment vehicle|mortgage note|real estate offering|property investment entity)\b',
}
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def features(t):
 t=re.sub('[^a-z0-9\n:]+',' ',t.lower())
 customer=t.split('product:')[0]
 market=t.split('market:')[-1]
 return [int(bool(re.search(p,customer if k.endswith('buyer') else market if k=='benefits_market' else t))) for k,p in PATTERNS.items()]
def measure(y,p,accepted):
 pred=np.array(['Low','Medium','High'])[p.argmax(1)];truth=y!='Low';sel=accepted&(pred!='Low')
 tp=int(sum(sel&truth));fp=int(sum(sel&~truth));fn=int(sum(~sel&truth))
 return dict(coverage=float(accepted.mean()),review_count=int(sum(~accepted)),tp=tp,fp=fp,fn_including_deferred=fn,precision=tp/(tp+fp) if tp+fp else None,recall=tp/sum(truth),accepted_accuracy=float(np.mean(pred[accepted]==y[accepted])) if accepted.any() else None,macro_f1_full_predictions=float(f1_score(y,pred,labels=['Low','Medium','High'],average='macro',zero_division=0)),relevant_deferred=int(sum(~accepted&truth)))
def main():
 if O.exists():raise RuntimeError('Preserve first run; use a new version for revisions.')
 rows=read(D)['records'];folds=read(F)['assignments'];assert len(rows)==48==len({r['group_id'] for r in rows})
 texts=np.array([r['evidence_description'] for r in rows]);y=np.array([r['applicability'] for r in rows]);ids={r['review_id']:i for i,r in enumerate(rows)};feat=np.array([features(t) for t in texts]);g=np.array([{'Low':0,'Medium':1,'High':3}[a] for a in y])
 O.mkdir();protocol=dict(dataset_sha256=sha(D),folds_sha256=sha(F),script_sha256=sha(Path(__file__)),features=PATTERNS,thresholds=[0,.05,.10,.15],uncertainty_rule='Defer if difference between largest and second largest class probability is below threshold. Scores are not calibrated confidence.',feature_weight=1,selection='Fixed ablation and tradeoff table; no best threshold selected',scope='48 development companies only; H10 and all historical tests excluded; post-H10 hypothesis, not an independent validation; no deployment; no hard entity exclusion',training='TFIDF English stopwords, unicode accents, sublinear TF, ngrams 1-2; LR C=1 balanced lbfgs max_iter=2000 random_state=20261021. Fit vocabulary on each training fold only.')
 save(O/'protocol.json',protocol)
 records=[];metrics=[];ranking=[]
 for seed in sorted({f['seed'] for f in folds}):
  for method in ['baseline','evidence_indicators']:
   allp=np.full((48,3),np.nan)
   for f in [f for f in folds if f['seed']==seed]:
    tr=np.array([ids[i] for i in f['train_ids']]);va=np.array([ids[i] for i in f['validation_ids']]);assert not set(tr)&set(va)
    v=TfidfVectorizer(stop_words='english',strip_accents='unicode',sublinear_tf=True,ngram_range=(1,2));a=v.fit_transform(texts[tr]);z=v.transform(texts[va])
    if method!='baseline':a=hstack([a,csr_matrix(feat[tr])]);z=hstack([z,csr_matrix(feat[va])])
    c=LogisticRegression(C=1,class_weight='balanced',solver='lbfgs',max_iter=2000,random_state=20261021).fit(a,y[tr]);p=c.predict_proba(z)[:,[list(c.classes_).index(k) for k in ['Low','Medium','High']]];allp[va]=p
    ranking.append(dict(seed=seed,fold=f['fold'],method=method,ndcg_at_10=float(ndcg_score([g[va]],[p@np.array([0,1,3])],k=10))))
    for j,i in enumerate(va):records.append(dict(seed=seed,fold=f['fold'],method=method,review_id=rows[i]['review_id'],actual=y[i],probabilities=p[j].tolist()))
   assert np.isfinite(allp).all();sort=np.sort(allp,axis=1);margin=sort[:,-1]-sort[:,-2]
   for t in protocol['thresholds']:metrics.append(dict(seed=seed,method=method,margin_threshold=t,**measure(y,allp,margin>=t)))
  print('Finished',seed,flush=True)
 summary=[]
 for method in ['baseline','evidence_indicators']:
  for t in protocol['thresholds']:
   rr=[m for m in metrics if m['method']==method and m['margin_threshold']==t];s=dict(method=method,threshold=t)
   for k in rr[0]:
    if k not in ['seed','method','margin_threshold']:s[k]=float(np.mean([r[k] for r in rr if r[k] is not None])) if any(r[k] is not None for r in rr) else None
   s['within_fold_ndcg_at_10']=float(np.mean([r['ndcg_at_10'] for r in ranking if r['method']==method]));summary.append(s)
 save(O/'predictions.json',dict(class_order=['Low','Medium','High'],records=records));save(O/'metrics.json',dict(summary=summary,repetitions=metrics,ranking=ranking));save(O/'feature_audit.json',dict(feature_order=list(PATTERNS),support=dict(zip(PATTERNS,feat.sum(0).tolist())),records=[dict(review_id=r['review_id'],company=r['company'],indicators=feat[i].tolist()) for i,r in enumerate(rows)]))
 md='# Business evidence and uncertainty experiment\n\nDevelopment-only: 48 companies, same 10 repeated four-fold partitions. No H10 rescoring, training on test labels, label changes, or deployment. Features and thresholds were fixed before this run, after inspecting H10 errors. Repeats are dependent and these are exploratory development results.\n\n| Model | Margin cutoff | Coverage | Precision | Recall incl. deferred | False positives | Deferred relevant |\n|---|---:|---:|---:|---:|---:|---:|\n'
 for s in summary:md+=f"| {s['method']} | {s['threshold']:.2f} | {s['coverage']:.1%} | {s['precision']:.1%} | {s['recall']:.1%} | {s['fp']:.1f} | {s['relevant_deferred']:.1f} |\n"
 md+='\nCounts are averages per 48-company repeat. Relevant means Medium or High. Deferred cases require human review, not a Low label; recall includes missed/deferred relevant companies. Precision is calculated only among accepted relevant predictions. A margin is an uncalibrated score gap, not a confidence guarantee. No threshold was selected as optimal.\n\n'
 for s in summary:
  if s['threshold']==0:md+=f"{s['method']}: three-class macro F1 {s['macro_f1_full_predictions']:.1%}; within-fold NDCG@10 {s['within_fold_ndcg_at_10']:.1%}.\n\n"
 md+='Investment-vehicle indicator support: '+str(int(feat[:,-1].sum()))+'. This dataset cannot validate rejection of investment entities. The indicator adds no learned discrimination when absent in training. Do not deploy a hard exclusion from this experiment. Needed next: a separate, sourced development expansion covering investment vehicles, operating property/financial technology firms, and transferable corporate workflows, labeled before a new experiment; retain H10 as the historical result.\n'
 (O/'REPORT.md').write_text(md);save(O/'manifest.json',dict(files_sha256={p.name:sha(p) for p in O.iterdir()}));print(md)
if __name__=='__main__':main()
