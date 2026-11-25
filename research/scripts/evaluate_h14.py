"""Validate/freeze submitted H14 labels, then score frozen models once. No fitting."""
import json,hashlib,re,sys,shutil
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.sparse import csr_matrix,hstack
from scipy.special import softmax
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import f1_score,confusion_matrix,ndcg_score
R=Path(__file__).resolve().parents[1];P=R/'outputs/h14_review_2026-11-16';L=R/'outputs/h14_labels_2026-11-16';O=R/'outputs/h14_evaluation_2026-11-16';CL=['Low','Medium','High']
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.write_text(json.dumps(x,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def freeze(src):
 if L.exists():raise ValueError('Preserve first label submission')
 a=read(src);packet=read(P/'review-packet.json');rows=packet['records'];aa={x['review_id']:x for x in a['records']}
 assert a['version']=='h14-answers-v1' and a['packet_sha256']==sha(P/'review-packet.json')
 assert len(aa)==len(a['records'])==30 and set(aa)=={x['review_id'] for x in rows}
 for r in rows:
  x=aa[r['review_id']];field='fund_interest' if r['entity_type']=='fund' else 'capability_fit';other='capability_fit' if field=='fund_interest' else 'fund_interest'
  assert x[field] in CL+['Unknown'] and x[other] is None
  assert x['funding_eligibility'] in [None,'Eligible','Ineligible','Unknown']
  assert x['reviewer_note'] is None or isinstance(x['reviewer_note'],str)
 eligible=[r['review_id'] for r in rows if r['entity_type']=='operating' and r['description_sourced'] and aa[r['review_id']]['capability_fit'] in CL and not r.get('excluded_identity_overlap')]
 L.mkdir();shutil.copyfile(src,L/'submitted-answers.json')
 save(L/'validation.json',dict(packet_sha256=a['packet_sha256'],submitted_sha256=sha(src),ratings_preserved_verbatim=True,complete=True,counts=dict(Counter(x['capability_fit'] or ('Fund '+x['fund_interest']) for x in aa.values())),primary_ids=eligible,excluded_unresolved=[r['review_id'] for r in rows if r['entity_type']=='unresolved'],fund_ids=[r['review_id'] for r in rows if r['entity_type']=='fund'],unknown_labels=sum((x['capability_fit'] or x['fund_interest'])=='Unknown' for x in aa.values()),issues=[dict(review_id='H14-001',issue='Funding Eligible contradicts note saying ineligible; preserve raw, unresolved optional field, excluded from capability analysis.'),dict(review_id='H14-013',issue='Low with insufficient-knowledge note; preserve Low, excluded by frozen unresolved-evidence routing.'),dict(review_id='H14-015',issue='Reviewer describes ventures firm; preserve note, no post-label routing change; excluded as pre-existing unresolved.'),dict(review_id='H14-016',issue='Reviewer adds iSmash identity claim; not verified or added to model text; remains excluded as pre-existing unresolved.'),dict(review_id='H14-018',issue='Reviewer describes drone company; not verified or added to model text; remains excluded as pre-existing unresolved.')],decision='Evaluate unchanged sourced operating subset only; unresolved identities and optional eligibility conflict do not affect primary denominator. No new research, relabeling, rerouting, or model input changes after labels.'))
 print('Validated and froze',len(eligible),'primary operating cases')
def predict(model,rows):
 opts=dict(model['vectorizer']);opts['ngram_range']=tuple(opts['ngram_range']);v=TfidfVectorizer(vocabulary=model['vocabulary'],**opts);v.idf_=np.array(model['idf']);a=v.transform([r['evidence_description'] for r in rows])
 if model['indicator_weight']:
  extra=[]
  for r in rows:
   t=re.sub('[^a-z0-9\n:]+',' ',r['evidence_description'].lower());customer=t.split('product:')[0];market=t.split('market:')[-1]
   extra.append([int(bool(re.search(model['indicator_patterns'][k],customer if k.endswith('buyer') else market if k=='benefits_market' else t))) for k in model['indicator_order']])
  a=hstack([a,csr_matrix(model['indicator_weight']*np.array(extra))])
 q=softmax(a@np.array(model['coefficients']).T+np.array(model['intercept']),axis=1)
 return q[:,[model['classes'].index(k) for k in CL]]
def metrics(records):
 y=np.array([r['actual'] for r in records]);pred=np.array([r['predicted'] for r in records]);g=np.array([{'Low':0,'Medium':1,'High':3}[x] for x in y]);s=np.array([r['ranking_score'] for r in records]);rel=y!='Low';sel=pred!='Low';tp=int(sum(rel&sel));fp=int(sum(~rel&sel));fn=int(sum(rel&~sel));tn=int(sum(~rel&~sel));cm=confusion_matrix(y,pred,labels=CL)
 m=dict(n=len(y),class_counts={k:int(sum(y==k)) for k in CL},macro_f1=float(f1_score(y,pred,labels=CL,average='macro',zero_division=0)),accuracy=float(np.mean(y==pred)),confusion_matrix=cm.tolist(),confusion_order=CL,per_class_recall={k:float(cm[i,i]/cm[i].sum()) if cm[i].sum() else None for i,k in enumerate(CL)},binary=dict(tp=tp,fp=fp,fn=fn,tn=tn,precision=tp/(tp+fp) if tp+fp else None,recall=tp/(tp+fn) if tp+fn else None),ranking={})
 for k in [10,20]:
  if len(y)<k:continue
  left=k;hits=0
  for val in sorted(set(s),reverse=True):
   mask=s==val;take=min(left,int(mask.sum()));hits+=take*float(rel[mask].mean());left-=take
   if not left:break
  m['ranking'][str(k)]=dict(precision=hits/k,recall=hits/int(rel.sum()) if rel.sum() else None,ndcg=float(ndcg_score([g],[s],k=k)) if g.sum() else None,expected_random_precision=float(rel.mean()))
 return m
def evaluate():
 if O.exists():raise ValueError('Preserve first evaluation')
 manifest=read(P/'manifest.json')['files_sha256']
 for p,h in manifest.items():assert sha(R.parent/p)==h,p
 val=read(L/'validation.json');assert sha(L/'submitted-answers.json')==val['submitted_sha256']
 aa={x['review_id']:x for x in read(L/'submitted-answers.json')['records']};rows=[r for r in read(P/'review-packet.json')['records'] if r['review_id'] in val['primary_ids']];assert len(rows)==21
 O.mkdir();save(O/'protocol.json',dict(packet_sha256=sha(P/'review-packet.json'),labels_sha256=sha(L/'submitted-answers.json'),model_hashes=read(P/'protocol.json')['frozen_hashes'],script_sha256=sha(Path(__file__)),primary_ids=val['primary_ids'],fit_count=0,tuning=False,scope='Frozen sourced operating subset; 21/30 selected; 7 unresolved excluded; 2 funds separate; no changed evidence or ratings',ranking='P(Medium)+3P(High), rounded 12 decimals, gains 0/1/3, expected tie credit',primary='candidate versus before-corrections',secondary='tfidf-baseline',source_strata='Small source samples; absent-class recall null; macro F1 fixed 3 labels; absent classes contribute zero.'))
 records=[]
 for name in ['candidate','before-corrections','tfidf-baseline']:
  model=read(P/(name+'-model.json'));q=predict(model,rows);assert np.isfinite(q).all() and np.allclose(q.sum(1),1)
  for r,p in zip(rows,q):records.append(dict(model=name,review_id=r['review_id'],company=r['company'],source_group=r['source_group'],actual=aa[r['review_id']]['capability_fit'],predicted=CL[int(p.argmax())],probabilities=p.tolist(),ranking_score=round(float(p@np.array([0,1,3])),12)))
 save(O/'predictions.json',dict(class_order=CL,records=records));records=read(O/'predictions.json')['records']
 result={name:dict(overall=metrics([r for r in records if r['model']==name]),by_source={lane:metrics([r for r in records if r['model']==name and r['source_group']==lane]) for lane in ['SEC-containing','news-only']}) for name in ['candidate','before-corrections','tfidf-baseline']}
 save(O/'metrics.json',result);save(O/'validation.json',dict(prediction_rows=len(records),companies_scored=len(rows),all_models_same_ids=True,ratings_unchanged=True,no_fitting=True,no_test_evidence_changes=True))
 print(json.dumps({k:v['overall'] for k,v in result.items()},indent=2))
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze(Path(sys.argv[2]))
 elif sys.argv[1]=='evaluate':evaluate()
 else:raise ValueError('Use freeze <answers> or evaluate')
