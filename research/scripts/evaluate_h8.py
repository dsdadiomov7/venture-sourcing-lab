"""Evaluate frozen D7 methods on frozen H8 labels. Never fit or tune."""
import json,hashlib,html,collections,platform
from pathlib import Path
import numpy as np
from scipy.special import expit
from sklearn.feature_extraction.text import TfidfVectorizer
from compare_d7_applicability import keyword,score_record,metrics,METHODS,NAMES
R=Path(__file__).resolve().parents[1];O=R/'outputs/h8_evaluation_2026-10-16'
def load(p):return json.loads((R/p).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n')
def main():
 if O.exists():raise SystemExit('Preserve first evaluation; output exists.')
 base='outputs/h8_blind_review_2026-10-14/'
 protocol=load(base+'protocol.json');packet=load(base+'review-packet.json');labels=load('outputs/h8_labels_2026-10-16/labels.json')
 for p,h in {**protocol['frozen_artifacts_sha256'],**protocol['protected_input_sha256']}.items():assert sha(R/p)==h,p
 for p,h in load(base+'manifest.json')['files_sha256'].items():assert sha(R/base/p)==h,p
 assert labels['labels_frozen'] and labels['packet_sha256']==sha(R/base/'review-packet.json')
 by={r['review_id']:r for r in labels['records']};rows=packet['records'];assert len(by)==len(rows)==30
 for r in rows:assert by[r['review_id']]['company']==r['company'] and by[r['review_id']]['applicability'] in ['High','Medium','Low','Unknown']
 cfg=load('config/unum_applicability_d7_v0_5.json');oldcfg=load('config/life_health_thesis.json');model=load('outputs/d7_applicability_comparison_2026-10-14/model.json')
 vc={**model['vectorizer_config'],'ngram_range':tuple(model['vectorizer_config']['ngram_range']),'vocabulary':model['vocabulary']}
 vector=TfidfVectorizer(**vc);vector.idf_=np.array(model['idf'])
 predictions=[]
 for r in rows:
  label=by[r['review_id']]['applicability'];sourced=r['description_sourced'];methods={n:{'score':None,'predicted_relevant':None,'status':'abstain_missing_description'} for n in METHODS}
  if sourced and r['eligible_for_test']:
   text=r['features']['product_description'];assert text.strip()
   prob=float(expit(np.asarray(vector.transform([text])@np.array(model['coef'])[0]).ravel()[0]+model['intercept'][0]))
   old=score_record({'product_description':text},oldcfg);new=keyword(text,cfg)
   vals=[(1.,True),(old['baseline_score'],old['baseline_label']!='low'),(new[0],bool(new[1])),(prob,prob>=model['threshold'])]
   methods={n:{'score':float(s),'predicted_relevant':bool(p),'status':'scored'} for n,(s,p) in zip(METHODS,vals)}
  predictions.append({'review_id':r['review_id'],'company':r['company'],'source_group':r['source_group'],'label':label,'description_sourced':sourced,'eligible_for_test':r['eligible_for_test'],'description_sha256':hashlib.sha256(r['features']['product_description'].encode()).hexdigest(),'methods':methods})
 result={}
 for lane in ['balanced_sample','SEC-containing','news-only']:
  allrows=[r for r in predictions if lane=='balanced_sample' or r['source_group']==lane];known=[r for r in allrows if r['label']!='Unknown' and r['eligible_for_test']];judged=[r for r in known if r['description_sourced']]
  y=np.array([int(r['label'] in ['High','Medium']) for r in judged]);g=np.array([{'High':3,'Medium':1,'Low':0}[r['label']] for r in judged]);totalpos=sum(r['label'] in ['High','Medium'] for r in known)
  result[lane]={'coverage':{'total':len(allrows),'known_labels':len(known),'unknown_labels':sum(r['label']=='Unknown' for r in allrows),'sourced_descriptions':sum(r['description_sourced'] for r in allrows),'scorable_known_labels':len(judged),'all_known_positives':totalpos,'scorable_positives':int(y.sum())},'methods':{}}
  for name in METHODS:
   scores=np.array([r['methods'][name]['score'] for r in judged]);pred=np.array([int(r['methods'][name]['predicted_relevant']) for r in judged]);m=metrics(y,g,scores,pred);m['all_known_positive_retrieval']=int(sum(y*pred))/totalpos if totalpos else None;result[lane]['methods'][name]=m
 O.mkdir();save(O/'predictions.json',{'records':predictions});save(O/'metrics.json',{'scope':'Frozen H8 archive test; conditional on sourced descriptions and known labels. No population weighting claimed.','labels':dict(collections.Counter(r['label'] for r in predictions)),'results':result})
 prov={'labels_frozen_commit':'b5d8baec9da0a84a99092a748b1fc0325d49910c','method_commit':protocol['method_commit'],'no_training_or_tuning':True,'notes_and_strategic_ratings_excluded':True,'previous_artifact_hashes_verified':True,'input_sha256':{p:sha(R/p) for p in [base+'protocol.json',base+'review-packet.json','outputs/h8_labels_2026-10-16/labels.json',*protocol['frozen_artifacts_sha256']]},'python':platform.python_version()};save(O/'provenance.json',prov)
 pct=lambda n:f'{100*n:.1f}%';summary=result['balanced_sample'];lines=['# H8: unseen-company evaluation','', 'October 16, 2026. Frozen D7 model and rules; no retraining or threshold changes.','', '30 archive records: 6 Medium, 22 Low, 2 Unknown. There are no High labels. 22 records have sourced descriptions and known labels; these include 4 relevant companies. The other 8 cause abstention, including 2 additional Medium ratings. Reviewer notes were not used to fill missing descriptions.','', '| Method | Precision | Recall | F1 | P@5 | R@5 | NDCG@5 | P@10 | R@10 | NDCG@10 | All-positive retrieval |','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
 cols=['precision','recall','f1','precision_at_5','recall_at_5','ndcg_at_5','precision_at_10','recall_at_10','ndcg_at_10','all_known_positive_retrieval']
 for n in METHODS:lines.append('| '+NAMES[n]+' | '+' | '.join(pct(summary['methods'][n][k]) for k in cols)+' |')
 lines+=['','Precision, recall and ranking metrics above are conditional on the 22 scorable known-label records. All-positive retrieval uses all 6 human positives, so missing descriptions count as unretrieved opportunities. Always review uses the same evidence restriction for a fair method comparison. Ties receive expected credit; gains High=3, Medium=1, Low=0.','', '## Source coverage and classifier results','', '| Source | Sourced / total | Scorable positives | TP | FP | FN | TN | Precision | Recall |','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
 for lane in ['SEC-containing','news-only']:
  x=result[lane];c=x['coverage'];m=x['methods']['tfidf_logistic'];cm=m['confusion_matrix'];lines.append(f"| {lane} | {c['sourced_descriptions']}/{c['total']} | {c['scorable_positives']} | {cm[1][1]} | {cm[0][1]} | {cm[1][0]} | {cm[0][0]} | {pct(m['precision'])} | {pct(m['recall'])} |")
 lines+=['','## Decisions for every company','','| Company | Human rating | Original keywords | Updated keywords | Classifier |','|---|---|---|---|---|']
 for r in predictions:
  decisions=['Abstain' if r['methods'][n]['predicted_relevant'] is None else 'Review' if r['methods'][n]['predicted_relevant'] else 'Skip' for n in METHODS[1:]];lines.append('| '+r['company']+' | '+r['label']+' | '+' | '.join(decisions)+' |')
 lines+=['','## Interpretation and limitations','','This test measures agreement with one reviewer on organizational applicability, not verified product truth, funding eligibility or investment quality. Some reviewer notes invoke geography, existing systems or hypothesized uses. They are preserved separately as judgments, not converted to verified company facts; no labels were revised to suit the model.','','Only four scorable positives means each missed positive changes conditional recall by 25 percentage points. The SEC slice has only one scorable positive. No significance or broad improvement claim is justified. There are no High ratings, so this sample cannot test whether High ranks above Medium.','','The sample is balanced 15 SEC / 15 news from an October 9 archive; it is not live population precision or a future temporal test. Eight descriptions are missing, disproportionately in SEC records. Conditional metrics can overstate end-to-end usefulness. Collector records also include non-venture entities and events. SEC securities amounts are not confirmed round sizes or open raises.','','Earlier embedding and local-LLM studies used earlier scopes and are not directly compared here. H8 remains excluded from training for this comparison. Preserve this first evaluation. Any later development should use separate examples, with a new test only if a new claim requires one.','','Next: consolidate the completed studies and data-quality findings into the capstone report and presentation; do not automatically request another labeling round.']
 md='\n'.join(lines)+'\n';(O/'report.md').write_text(md)
 # Self-contained readable report, preserving exact tables.
 parts=[];table=False
 for line in lines:
  if line.startswith('|'):
   if line.startswith('|---'):continue
   if not table:parts.append('<div class="scroll"><table>');table=True
   parts.append('<tr>'+''.join('<td>'+html.escape(v.strip())+'</td>' for v in line.strip('|').split('|'))+'</tr>');continue
  if table:parts.append('</table></div>');table=False
  if line.startswith('# '):parts.append('<h1>'+html.escape(line[2:])+'</h1>')
  elif line.startswith('## '):parts.append('<h2>'+html.escape(line[3:])+'</h2>')
  elif line:parts.append('<p>'+html.escape(line)+'</p>')
 (O/'report.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>H8 evaluation</title><style>body{font:16px/1.6 system-ui;background:#edf3f1;color:#17372f;margin:0}main{max-width:1100px;margin:30px auto;padding:30px;background:white;border-radius:16px}h1{font-size:36px}h2{margin-top:36px}.scroll{overflow:auto}table{border-collapse:collapse;width:100%;font-size:13px}td{padding:10px;border-bottom:1px solid #ddd}tr:first-child{font-weight:bold;background:#e2eee8}@media print{main{margin:0;padding:0}body{background:white}}</style><main>'+''.join(parts)+'</main></html>')
 save(O/'manifest.json',{'script_sha256':sha(Path(__file__)),'files_sha256':{p.name:sha(p) for p in O.iterdir()}})
 print(json.dumps(result,indent=2))
if __name__=='__main__':main()
