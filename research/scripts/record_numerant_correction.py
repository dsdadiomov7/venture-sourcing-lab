"""Apply an explicit reviewer correction and score frozen predictions, without fitting."""
import copy
import csv
import hashlib
import json
from pathlib import Path
import numpy as np
from evaluate_r2_holdout import classify, rank_metrics

ROOT=Path(__file__).resolve().parents[1]
PRIOR=ROOT/'data/labels/r2_2026-10-06-revision-2.json'
LABELS=ROOT/'data/labels/r2_2026-10-06-revision-3.json'
INITIAL=ROOT/'outputs/r2_holdout_2026-10-06'
OUT=ROOT/'outputs/r2_numerant_correction_2026-10-06'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):
 p.parent.mkdir(parents=True,exist_ok=True)
 p.write_text(json.dumps(v,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def pct(v):return 'Undefined' if v is None else f'{100*v:.1f}%'

def main():
 prior=json.loads(PRIOR.read_text()); revised=copy.deepcopy(prior)
 target=next(r for r in revised['records'] if r['review_id']=='R2-012')
 assert target['company']=='Numerant, Inc.' and target['relevance_grade']==2
 assert target['labels_original']['relevance']=='High'
 correction={'review_id':'R2-012','company':'Numerant, Inc.','field':'relevance','before':'High','after':'Medium','before_grade':2,'after_grade':1,
  'authority':'explicit user correction in chat','user_message':'sorry its numerant should be meduim','date_pacific':'2026-10-06',
  'timing':'After original test results were disclosed; sensitivity analysis, not a new untouched test.'}
 target['labels_original']['relevance']='Medium';target['relevance_grade']=1
 target['reviewer_correction']=correction
 target['revision_review']['note']='User explicitly corrected Numerant to Medium. Replacement PitchBook page was not retrievable; identity, business rationale and funding details remain independently unverified.'
 revised.update({'revision':3,'revision_source':'explicit user chat correction','parent_revision_path':str(PRIOR.relative_to(ROOT)),
  'parent_revision_sha256':sha(PRIOR),'corrections_since_parent':[correction],
  'supersedes_for_current_labels':str(PRIOR.relative_to(ROOT)),
  'source_workbook_note':'Workbook (2) is the base. The chat correction is applied in normalized labels only; the uploaded workbook is unchanged.'})
 # No other row or financing label may change.
 oldby={r['review_id']:r for r in prior['records']}
 for r in revised['records']:
  if r['review_id']!='R2-012':assert r==oldby[r['review_id']]
  else:
   for k,v in r['labels_original'].items():
    if k!='relevance':assert v==oldby[r['review_id']]['labels_original'][k]
 save(LABELS,revised)
 by={r['review_id']:r for r in revised['records']}
 predictions=list(csv.DictReader((INITIAL/'predictions.csv').open()))
 assert len(predictions)==len(by)==50 and set(by)=={r['review_id'] for r in predictions}
 for row in predictions:row['submitted_label']=by[row['review_id']]['labels_original']['relevance']
 known=[r for r in predictions if by[r['review_id']]['relevance_grade'] is not None]
 y=np.asarray([by[r['review_id']]['relevance_grade'] for r in known]); names=['Low','Medium','High']
 before=json.loads((INITIAL/'metrics.json').read_text())
 result={'status':'post_result_explicit_human_correction_sensitivity','total':50,'known':len(known),'unknown':50-len(known),
  'class_counts':{n:int(sum(y==i)) for i,n in enumerate(names)},'correction':correction,'models':{},'subgroups':{},
  'provenance':{'original_predictions_sha256':sha(INITIAL/'predictions.csv'),'initial_metrics_sha256':sha(INITIAL/'metrics.json'),
    'prior_labels_sha256':sha(PRIOR),'revised_labels_sha256':sha(LABELS),'script_sha256':sha(Path(__file__)),
    'model_retrained':False,'predictions_or_features_modified':False,'independent_factual_verification':False}}
 for model,col,score in [('Trained classifier','classifier_label','classifier_score'),('Keyword baseline','keyword_label','keyword_score'),('Always Low',None,None)]:
  pred=np.asarray([names.index(r[col]) for r in known]) if col else np.zeros(len(y),dtype=int)
  value={'classification':classify(y,pred)}
  if score:
   value['ranking']=[rank_metrics(y.tolist(),[float(r[score]) for r in known],k) for k in [10,20]]
   all_y=[by[r['review_id']]['relevance_grade'] for r in predictions];all_s=[float(r[score]) for r in predictions]
   value['all_50_precision_bounds']=[{'k':k,'lower':rank_metrics([g if g is not None else 0 for g in all_y],all_s,k)['precision'],'upper':rank_metrics([g if g is not None else 1 for g in all_y],all_s,k)['precision']} for k in [10,20]]
  assert value['classification']['broad_relevance']==before['models'][model]['classification']['broad_relevance']
  result['models'][model]=value
 for group,field,want in [('SEC-containing','source_group','SEC-containing'),('News-only','source_group','News-only'),('Description sourced','description_status','sourced'),('Description missing','description_status','missing_or_ambiguous')]:
  allrows=[r for r in predictions if r[field]==want];rows=[r for r in known if r[field]==want]
  truth=np.asarray([by[r['review_id']]['relevance_grade'] for r in rows])
  result['subgroups'][group]={'total':len(allrows),'known':len(rows),'unknown':len(allrows)-len(rows),
   **{name:classify(truth,np.asarray([names.index(r[col]) for r in rows])) for name,col in [('Trained classifier','classifier_label'),('Keyword baseline','keyword_label')]}}
 save(OUT/'metrics.json',result)
 with (OUT/'predictions.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(predictions[0]));w.writeheader();w.writerows(predictions)
 lines=['# Numerant relevance correction','',
  'October 6, 2026. The reviewer explicitly corrected Numerant, Inc. (R2-012) from High to Medium in chat. The prior uploaded workbook and original test results remain unchanged. Current normalized labels are revision 3.','',
  'Current counts: 32 Low, 9 Medium, 7 High, and 2 Insufficient information. Funding stage, financing evidence and recency labels are unchanged. The correction supplies a relevance judgment; it does not independently verify company identity or financing details.','',
  'Metrics were recomputed from the original saved predictions. No training, inference rerun, feature updates or threshold changes occurred. Because the correction followed disclosure of results, these are sensitivity results, not a new independent test.','',
  '| Measure | Classifier original | Classifier corrected | Keywords original | Keywords corrected |',
  '|---|---:|---:|---:|---:|']
 for label,key in [('Broad precision','precision'),('Broad recall','recall'),('Broad F1','f1'),('Three-class macro F1','macro_f1'),('Accuracy','accuracy')]:
  values=[]
  for name in ['Trained classifier','Keyword baseline']:
   for source in [before,result]:
    m=source['models'][name]['classification']
    v=m['broad_relevance'][key] if key in ['precision','recall','f1'] else m[key]
    values.append(pct(v['value'] if isinstance(v,dict) else v))
  lines.append('| '+label+' | '+' | '.join(values)+' |')
 lines+=['','Medium and High both count as relevant, so binary precision, recall and F1 are unchanged. Both models predict Low for Numerant, so exact accuracy is also unchanged. Class-specific denominators and graded ranking gains change.','',
  '| Model | K | Precision@K | Recall@K | Original NDCG@K | Corrected NDCG@K |','|---|---:|---:|---:|---:|---:|']
 for name in ['Trained classifier','Keyword baseline']:
  for old,new in zip(before['models'][name]['ranking'],result['models'][name]['ranking']):
   lines.append(f"| {name} | {new['k']} | {pct(new['precision'])} | {pct(new['recall'])} | {old['ndcg_exponential_gain']:.3f} | {new['ndcg_exponential_gain']:.3f} |")
 lines+=['','The top-10 classifier shortlist still contains 9 Medium/High companies. Neither model has changed or improved from this label correction. Graded metric changes are caused solely by the revised human judgment. One reviewer, limited rationale, unresolved source checks and a small enriched sample continue to limit generalization.','',
  'Reproduce with `python research/scripts/record_numerant_correction.py`. This asserts one changed relevance row, unchanged financing labels, and unchanged broad-relevance metrics. Full per-class metrics, confusion matrices, confidence intervals, subgroup metrics and provenance are in metrics.json.','']
 (OUT/'report.md').write_text('\n'.join(lines))
 print(json.dumps({'counts':result['class_counts'],'models':{n:{'macro_f1':v['classification']['macro_f1'],'broad_f1':v['classification']['broad_relevance']['f1']} for n,v in result['models'].items()}}))

if __name__=='__main__':main()
