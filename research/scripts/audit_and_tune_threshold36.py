"""Nested threshold development experiment; preserve prior outputs and held-out tests."""
from collections import Counter,defaultdict
from pathlib import Path
import json,numpy as np
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import precision_score,recall_score,f1_score,fbeta_score,confusion_matrix
import train_development36 as base
R=base.ROOT; SETUP=R/'outputs/threshold_setup_2026-11-06'; OUT=R/'outputs/threshold_study_2026-11-06'
def probability(rows,ix,m,v,c):
 x=v.transform([rows[i][m.split('_')[0]+'_description'] for i in ix]);p=c.predict_proba(x)
 return p[:,1] if m.endswith('binary') else 1-p[:,list(c.classes_).index('Low')]
def measures(y,p):
 tn,fp,fn,tp=confusion_matrix(y,p,labels=[0,1]).ravel()
 return dict(precision=float(precision_score(y,p,zero_division=0)),recall=float(recall_score(y,p,zero_division=0)),f1=float(f1_score(y,p,zero_division=0)),f05=float(fbeta_score(y,p,beta=.5,zero_division=0)),tn=int(tn),fp=int(fp),fn=int(fn),tp=int(tp))
def run():
 if OUT.exists():raise ValueError('Output exists; preserve first result.')
 protocol=base.read(SETUP/'protocol.json')
 for p,h in protocol['input_sha256'].items():assert base.sha(R/p)==h,p
 cfg=base.read(base.SETUP/'protocol.json');rows=base.read(R/cfg['dataset'])['records'];folds=base.read(base.SETUP/'folds.json')['assignments'];ids={r['review_id']:i for i,r in enumerate(rows)}
 assert len(rows)==len(ids)==len({r['group_id'] for r in rows})==36
 y=np.array([r['applicability']!='Low' for r in rows]);grades=np.array([r['applicability'] for r in rows]);old=base.read(base.OUT/'predictions.json')['records'];oldmap={(r['seed'],r['review_id']):r for r in old}
 audit=defaultdict(list);pred=[];selections=[];inner_predictions=[];splitlog=[]
 for f in folds:
  tr=np.array([ids[i] for i in f['train_ids']]);va=np.array([ids[i] for i in f['validation_ids']]);assert not set(tr)&set(va)
  inner=list(StratifiedKFold(3,shuffle=True,random_state=20261106+f['seed']+f['fold']).split(tr,grades[tr]))
  for j,(it,iv) in enumerate(inner):
   assert not set(tr[it])&set(tr[iv]) and not set(va)&(set(tr[it])|set(tr[iv]))
   splitlog.append(dict(seed=f['seed'],fold=f['fold'],inner_fold=j,train_ids=[rows[i]['review_id'] for i in tr[it]],validation_ids=[rows[i]['review_id'] for i in tr[iv]]))
  for m in protocol['methods']:
   ins=np.full(len(tr),np.nan)
   for it,iv in inner:
    v,c=base.fit(rows,tr[it],m,cfg);ins[iv]=probability(rows,tr[iv],m,v,c)
   assert np.isfinite(ins).all()
   candidates=[dict(threshold=t,**measures(y[tr],ins>=t)) for t in protocol['thresholds']]
   best=max(candidates,key=lambda x:(x['f05'],x['recall'],-x['threshold']));t=best['threshold']
   selections.append(dict(seed=f['seed'],fold=f['fold'],method=m,threshold=t,candidates=candidates))
   inner_predictions.append(dict(seed=f['seed'],fold=f['fold'],method=m,ids=[rows[i]['review_id'] for i in tr],probabilities=ins.tolist()))
   v,c=base.fit(rows,tr,m,cfg);s=probability(rows,va,m,v,c)
   prior_scores,_=base.score(rows,va,m,v,c)
   for j,i in enumerate(va):
    prior=oldmap[(f['seed'],rows[i]['review_id'])]['methods'][m];assert abs(prior_scores[j]-prior['score'])<1e-10;assert bool(s[j]>=.5)==prior['predicted_relevant']
    pred.append(dict(seed=f['seed'],fold=f['fold'],review_id=rows[i]['review_id'],method=m,probability=float(s[j]),threshold=t,fixed=bool(s[j]>=.5),selected=bool(s[j]>=t)))
    if m=='original_binary' and not y[i] and s[j]>=.5:
     x=v.transform([rows[i]['original_description']]);terms=v.get_feature_names_out();contrib=x.data*c.coef_[0,x.indices];logit=float(c.intercept_[0]+sum(contrib));assert abs(1/(1+np.exp(-logit))-s[j])<1e-12
     order=np.argsort(-contrib);audit[rows[i]['review_id']].append(dict(seed=f['seed'],probability=float(s[j]),intercept=float(c.intercept_[0]),feature_sum=float(sum(contrib)),positive_terms=[dict(term=str(terms[x.indices[k]]),contribution=float(contrib[k])) for k in order if contrib[k]>0][:8]))
 results=[]
 for seed in sorted({f['seed'] for f in folds}):
  for m in protocol['methods']:
   pp=[p for p in pred if p['seed']==seed and p['method']==m];assert len({p['review_id'] for p in pp})==36
   yy=np.array([y[ids[p['review_id']]] for p in pp]);fixed=np.array([p['fixed'] for p in pp]);selected=np.array([p['selected'] for p in pp])
   assert not np.any(selected&~fixed)
   results.append(dict(seed=seed,method=m,fixed=measures(yy,fixed),selected=measures(yy,selected)))
 summary={m:{version:{k:float(np.mean([x[version][k] for x in results if x['method']==m])) for k in results[0]['fixed']} for version in ['fixed','selected']} for m in protocol['methods']}
 auditrows=[]
 for rid,events in audit.items():
  termweights=defaultdict(list)
  for e in events:
   for term in e['positive_terms']:termweights[term['term']].append(term['contribution'])
  auditrows.append(dict(review_id=rid,company=rows[ids[rid]]['company'],label='Low',false_positive_splits=len(events),top_positive_terms=[dict(term=t,appearances=len(v),mean_contribution=float(np.mean(v))) for t,v in sorted(termweights.items(),key=lambda kv:(-len(kv[1]),-np.mean(kv[1])))[:6]],events=events))
 auditrows.sort(key=lambda x:(-x['false_positive_splits'],x['company']))
 OUT.mkdir();base.save(OUT/'metrics.json',dict(summary=summary,repetitions=results));base.save(OUT/'predictions.json',{'records':pred});base.save(OUT/'threshold_selection.json',{'records':selections});base.save(OUT/'inner_predictions.json',{'records':inner_predictions});base.save(OUT/'inner_splits.json',{'records':splitlog});base.save(OUT/'false_positive_audit.json',{'records':auditrows})
 base.save(OUT/'provenance.json',dict(input_sha256=protocol['input_sha256'],protocol_sha256=base.sha(SETUP/'protocol.json'),script_sha256=base.sha(Path(__file__)),old_outer_predictions_reproduced=True,outer_labels_used_for_threshold_selection=False,test_sets_scored=False,deployed=False))
 md='# Threshold selection and false-positive audit\n\n36 development companies; 10 repeated four-fold outer splits; threshold chosen from three-fold inner out-of-fold predictions using F0.5. Each outer validation company is excluded from all fitting and cutoff selection for its prediction.\n\n| Model | Cutoff | Precision | Recall | F1 | F0.5 | False positives | False negatives |\n|---|---|---:|---:|---:|---:|---:|---:|\n'
 for m,versions in summary.items():
  for version,s in versions.items():md+='| '+m+' | '+version+' | '+' | '.join(f'{100*s[k]:.1f}%' for k in ['precision','recall','f1','f05'])+f" | {s['fp']:.1f} | {s['fn']:.1f} |\n"
 md+='\nCounts are mean per 36-company repeat, not counts of independent companies. Fixed means 0.5; selected means inner-fold selection on the fixed grid 0.5–0.9. Precision is zero when nothing is selected. F0.5 favors precision; this choice was frozen before this run.\n\n## Repeated original-binary false positives\n\n| Company rated Low | False-positive splits / 10 | Frequent positive model terms |\n|---|---:|---|\n'
 for a in auditrows:md+=f"| {a['company']} | {a['false_positive_splits']} | "+', '.join(t['term'] for t in a['top_positive_terms'][:4])+' |\n'
 md+='\nTerms are exact linear-model contributions in the folds where the company was excluded from training; they are not verified explanations of business fit. Correlated terms and the intercept also matter. Full decompositions are saved.\n\n## Limits\n\nThis is development work prompted by earlier inspection of the same outer data, not an untouched test. The original keyword baseline on these companies was precision/recall/F1 76.2%; no keywords were edited here. No source text, reviewer label, classifier, or ranking score was changed. Thresholds change selection, not ranking quality. The sample is small, selected, and single-reviewer; repeated splits are dependent. No new final model or deployment cutoff has been selected. Preserve the historical F1/U5/H8 results.\n'
 (OUT/'README.md').write_text(md);base.save(OUT/'manifest.json',{'files_sha256':{p.name:base.sha(p) for p in OUT.iterdir()}})
 print(md)
if __name__=='__main__':run()
