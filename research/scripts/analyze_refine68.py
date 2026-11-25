"""Audit repeated development errors and test one fixed indicator-weight reduction."""
import json,hashlib,collections,platform
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix,hstack
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score,precision_score,recall_score,ndcg_score
import sklearn
from compare_operating68 import features,PATTERNS
R=Path(__file__).resolve().parents[1];O=R/'outputs/error_refinement68_2026-11-09';S=R/'outputs/development68_setup_2026-11-09';P=R/'outputs/operating68_comparison_2026-11-09'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(O/n).write_text(json.dumps(v,separators=(',',':'))+'\n')
LABELS=['Low','Medium','High'];GAIN=np.array([0,1,3])
def main():
 if O.exists():raise ValueError('Preserve original experiment')
 rows=read(S/'operating-dataset.json')['records'];folds=read(S/'folds.json')['assignments'];old=read(P/'predictions.json')['records'];ids={r['review_id']:i for i,r in enumerate(rows)};y=np.array([r['applicability'] for r in rows]);texts=np.array([r['evidence_description'] for r in rows]);ff=np.array([features(t) for t in texts]);assert len(rows)==68
 O.mkdir();save('protocol.json',dict(created_on='2026-11-09',hypothesis='Fixed unit-weight binary indicators may dominate sparse textual evidence and cause repeated misses of transferable corporate workflows.',candidate='Same TFIDF + multinomial LR; scale all six binary evidence indicators from 1.0 to 0.25. No other changes.',candidate_count=1,primary_metric='Three-class macro F1',secondary_metric='Within-fold NDCG@10 among 17 validation companies',decision_rule='Consider candidate for a later frozen test only if mean macro F1 and mean within-fold NDCG@10 both exceed baseline; otherwise retain baseline. No deployment.',selection_bias='Hypothesis selected after inspecting these same development predictions; this is exploratory adaptive development, not independent evidence.',input_sha256={str(p.relative_to(R)):sha(p) for p in [S/'operating-dataset.json',S/'folds.json',P/'predictions.json',R/'scripts/compare_operating68.py',Path(__file__)]},features=PATTERNS,predictors='evidence_description only; no reviewer notes, labels, names, source metadata or fund-interest rows',class_order=LABELS,ranking='P(Medium)+3P(High), expected tie credit',protected_tests_used=False,fund_rows_used=False))
 pred=list(old)
 for f in folds:
  tr=np.array([ids[i] for i in f['train_ids']]);va=np.array([ids[i] for i in f['validation_ids']]);assert len(tr)==51 and len(va)==17 and not set(tr)&set(va)
  v=TfidfVectorizer(stop_words='english',strip_accents='unicode',sublinear_tf=True,ngram_range=(1,2));a=v.fit_transform(texts[tr]);z=v.transform(texts[va]);a=hstack([a,csr_matrix(.25*ff[tr])]);z=hstack([z,csr_matrix(.25*ff[va])]);c=LogisticRegression(C=1,class_weight='balanced',solver='lbfgs',max_iter=2000,random_state=20261021).fit(a,y[tr]);prob=c.predict_proba(z)[:,[list(c.classes_).index(k) for k in LABELS]]
  for j,i in enumerate(va):pred.append(dict(seed=f['seed'],fold=f['fold'],method='soft_indicators',review_id=rows[i]['review_id'],actual=y[i],probabilities=prob[j].tolist()))
 methods=['baseline','evidence_indicators','soft_indicators'];reps=[];rank=[];audit=[]
 for method in methods:
  for seed in sorted({f['seed'] for f in folds}):
   q=[x for x in pred if x['method']==method and x['seed']==seed];assert len(q)==68
   yt=np.array([x['actual'] for x in q]);yp=np.array([LABELS[np.argmax(x['probabilities'])] for x in q]);reps.append(dict(method=method,seed=seed,precision=float(precision_score(yt!='Low',yp!='Low',zero_division=0)),recall=float(recall_score(yt!='Low',yp!='Low',zero_division=0)),macro_f1=float(f1_score(yt,yp,labels=LABELS,average='macro',zero_division=0)),fp=int(sum((yt=='Low')&(yp!='Low'))),fn=int(sum((yt!='Low')&(yp=='Low')))))
   for f in [f for f in folds if f['seed']==seed]:
    z=[x for x in q if x['fold']==f['fold']];g=np.array([GAIN[LABELS.index(x['actual'])] for x in z]);scores=np.array([np.array(x['probabilities'])@GAIN for x in z]);order=np.argsort(-scores);cut=scores[order[9]];above=scores>cut;ties=scores==cut;credit=float(sum((g>0)&above)+(10-sum(above))*np.mean((g>0)[ties]));rank.append(dict(method=method,seed=seed,fold=f['fold'],precision_at_10=credit/10,recall_at_10=credit/sum(g>0),ndcg_at_10=float(ndcg_score([g],[scores],k=10))))
  for r in rows:
   q=[x for x in pred if x['method']==method and x['review_id']==r['review_id']];hist=collections.Counter(LABELS[np.argmax(x['probabilities'])] for x in q);actual=r['applicability'];binary=sum((LABELS[np.argmax(x['probabilities'])]=='Low')!=(actual=='Low') for x in q);percentiles=[];top10=0
   for x in q:
    cohort=[z for z in pred if (z['method'],z['seed'],z['fold'])==(method,x['seed'],x['fold'])];s=np.array(x['probabilities'])@GAIN;ss=np.array([np.array(z['probabilities'])@GAIN for z in cohort]);midrank=1+sum(ss>s)+(sum(ss==s)-1)/2;percentiles.append((midrank-1)/16);top10+=float(min(1,max(0,(10-sum(ss>s))/sum(ss==s))))
   audit.append(dict(method=method,review_id=r['review_id'],company=r['company'],actual=actual,prediction_counts=dict(hist),binary_errors_out_of_10=int(binary),class_errors_out_of_10=10-hist[actual],mean_rank_percentile=float(np.mean(percentiles)),expected_top10_appearances_out_of_10=top10))
 summary={}
 for method in methods:
  rr=[x for x in reps if x['method']==method];kk=[x for x in rank if x['method']==method];summary[method]={k:float(np.mean([x[k] for x in rr])) for k in ['precision','recall','macro_f1','fp','fn']};summary[method].update({k:float(np.mean([x[k] for x in kk])) for k in ['precision_at_10','recall_at_10','ndcg_at_10']})
 wins=all(summary['soft_indicators'][k]>summary['baseline'][k] for k in ['macro_f1','ndcg_at_10']);decision='soft_indicators candidate for future frozen test' if wins else 'retain baseline; fixed refinement did not meet both criteria'
 save('predictions.json',dict(class_order=LABELS,records=pred));save('error-audit.json',dict(records=audit));save('metrics.json',dict(summary=summary,repetitions=reps,fold_ranking=rank,decision=decision));save('provenance.json',dict(script_sha256=sha(Path(__file__)),python=platform.python_version(),sklearn=sklearn.__version__,new_fits=40,full_data_production_model_fit=False,labels_modified=False,deployed=False))
 md='# Repeated error analysis and one focused refinement\n\n68 operating-company examples; 10 repeated four-fold partitions. Each prediction excludes its company from training. Repeated partitions reuse the same companies and are not independent samples. Fund interest is separate. No protected test was rescored.\n\n## Controlled comparison on the same companies\n\n| Method | Precision | Recall | Macro F1 | P@10 | NDCG@10 |\n|---|---:|---:|---:|---:|---:|\n'
 for method,s in summary.items():md+='| '+method+' | '+' | '.join(f'{s[k]:.1%}' for k in ['precision','recall','macro_f1','precision_at_10','ndcg_at_10'])+' |\n'
 md+='\nBinary relevance combines Medium and High. Macro F1 averages Low/Medium/High equally. Ranking uses grades 0/1/3. P@10 and NDCG@10 are averaged within 17-company validation folds, not a global production top ten.\n\n## Repeated errors\n\n| Method | Company | Your label | Model labels over 10 repeats | Binary errors |\n|---|---|---|---|---:|\n'
 for method in methods:
  for x in sorted([x for x in audit if x['method']==method],key=lambda x:(-x['binary_errors_out_of_10'],-x['class_errors_out_of_10'],x['company']))[:8]:md+=f"| {method} | {x['company']} | {x['actual']} | {x['prediction_counts']} | {x['binary_errors_out_of_10']}/10 |\n"
 md+='\nFull audit records class errors, binary errors, average relative rank and expected top-ten appearances for every company. Relative ranks are within different 17-company cohorts; they are not a single ranked list.\n\n## Hypothesis and result\n\nThe unit-weight indicators repeatedly miss some transferable workflows, including finance and knowledge tools, and overselect some insurance/identity descriptions. This suggests dominance of broad indicators, but is not proof of the cause. We tested only a fixed weight reduction from 1.0 to 0.25, with the same text, labels, folds and classifier settings. No coefficient or label was manually assigned to a company.\n\nDecision: '+decision+'. No deployment or new production model fit.\n\n## Interpretation limits\n\nSome persistent errors may reflect preferences that public descriptions cannot explain. For example, Pathwork remains Low in the saved review despite a description of life/health underwriting capabilities. This is a prompt for understanding label criteria, not permission to change the label. Corporate applicability, existing internal solutions, geography and strategic interest must not be silently conflated. Reviewer notes are excluded from predictors.\n\nThis hypothesis was chosen after looking at the same development errors, so the result is exploratory. No statistical superiority claim; repeat ranges would not be confidence intervals. The sample is small, purposively assembled and rated by one reviewer. A fresh untouched sample is still needed after model selection.\n'
 (O/'REPORT.md').write_text(md);print(json.dumps(dict(summary=summary,decision=decision),indent=2))
if __name__=='__main__':main()
