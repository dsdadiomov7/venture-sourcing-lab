"""Freeze one candidate and source-balanced unseen-company selection; never score test."""
import json,hashlib,platform
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
import sklearn
import train_development36 as b
from prepare_development_expansion import keys
R=b.ROOT;O=R/'outputs/h10_review_2026-11-09'
def main():
 if O.exists():raise ValueError('Frozen output exists')
 data='outputs/evidence48_2026-11-06/dataset.json';frame='outputs/final_review_2026-10-09/selection.json';reg='outputs/final_test_boundary_2026-10-06/registry.json';inv='outputs/label_reuse_audit_2026-10-19/inventory.json'
 packets=['outputs/final_review_2026-10-09/review-packet.json','outputs/unum_fresh_review_2026-10-13/review-packet.json','outputs/h8_blind_review_2026-10-14/review-packet.json','outputs/development_expansion_2026-10-14/review-packet.json','outputs/screening_development_2026-10-14/development-packet.json','outputs/reuse_review_2026-10-19/review-packet.json','outputs/d9_reuse_review_2026-11-06/review-packet.json']
 protected={tuple(k) for x in b.read(R/reg)['records'] for k in x['identity_keys']};prior=set()
 for x in b.read(R/inv)['review_rows']:protected.update(map(tuple,x['identity_keys']))
 rows=b.read(R/data)['records']
 for x in rows:protected.update(map(tuple,x['identity_keys']))
 for path in packets:
  for x in b.read(R/path)['records']:
   protected.update(keys(x));protected.update(map(tuple,x.get('identity_keys',[])));prior.update(v for v in [x.get('stable_company_id'),x.get('company_id'),x.get('group_id')] if v)
 eligible=[];excluded=[]
 for x in b.read(R/frame)['reconciled_candidates']:
  if x['stable_company_id'] in prior or keys(x)&protected:excluded.append(x['stable_company_id']);continue
  eligible.append({**x,'selection_order':hashlib.sha256(('h10-20261109-v1|'+x['stable_company_id']).encode()).hexdigest()})
 selected=[];counts={}
 for lane in ['SEC-containing','news-only']:
  pool=sorted([x for x in eligible if x['source_group']==lane],key=lambda x:x['selection_order']);counts[lane]=len(pool);selected+=pool[:15]
 selected.sort(key=lambda x:x['selection_order'])
 for i,x in enumerate(selected,1):x['review_id']=f'H10-{i:03}'
 assert len(selected)==30
 cfg=b.read(R/'outputs/classifier48_setup_2026-11-06/protocol.json');v=TfidfVectorizer(**cfg['fixed_vectorizer'],ngram_range=(1,2));xx=v.fit_transform([x['evidence_description'] for x in rows]);c=LogisticRegression(**cfg['fixed_classifier'],C=1.,class_weight='balanced').fit(xx,[x['applicability'] for x in rows]);
 model=dict(training_n=48,training_dataset_sha256=b.sha(R/data),vectorizer={**cfg['fixed_vectorizer'],'ngram_range':[1,2]},vocabulary={k:int(z) for k,z in v.vocabulary_.items()},idf=v.idf_.tolist(),classes=c.classes_.tolist(),coefficients=c.coef_.tolist(),intercept=c.intercept_.tolist(),classifier={**cfg['fixed_classifier'],'C':1.,'class_weight':'balanced'},input='Customer/Product/Workflow/Market factual fields serialized in that order; no company name, notes, source URLs, uncertainty metadata or labels.',predict='argmax class probability; ranking score P(Medium)+3*P(High); binary relevance predicted class in Medium/High')
 # Verify portable arrays reproduce fit on training text only; not performance evaluation.
 logits=xx@np.array(model['coefficients']).T+np.array(model['intercept']);expected=c.decision_function(xx);assert np.allclose(logits,expected,atol=1e-12)
 O.mkdir();b.save(O/'model.json',model);b.save(O/'keyword-baseline.json',b.read(R/'config/unum_applicability_d7_v0_5.json')['keyword_v0_5']);
 protocol=dict(version='h10-unseen-company-review-v1',created_on='2026-11-09',purpose='Unseen-company archive evaluation; not prospective live funding test',candidate='Fixed evidence-description TF-IDF multinomial logistic regression chosen for classification development gain, not claimed overall ranking superiority.',frozen_model_sha256=b.sha(O/'model.json'),frozen_keyword_sha256=b.sha(O/'keyword-baseline.json'),selection='15 SEC-containing and 15 news-only records with smallest salted SHA256 after prior-company exclusions; no relevance or model-score filtering.',seed='h10-20261109-v1',frame_note='Reconciled October 9 archive, not new November funding; source-balanced sample is not population-representative.',enrichment='Same factual checklist as evidence48: official site plus at most two directly relevant pages, LinkedIn fallback if needed. Keep unclear identity or missing description; no replacement. Recheck aliases after enrichment and exclude discovered prior overlap without replacement.',labels='One reviewer. High/Medium/Low/Unknown organizational applicability; strategic interest optional and separate. All inputs start blank. No score or suggested rating shown.',prediction_policy='No test predictions until human labels are complete, validated and frozen. No refitting or tuning with these labels.',evaluation=dict(primary_classification='Three-class macro precision, recall, F1 and confusion matrix; full sample and by source.',primary_ranking='P/R/NDCG@10/20 on known-label sourced eligible cases; one frozen model across test candidates.',grades={'Low':0,'Medium':1,'High':3},ties='Expected tie credit',unknown='Exclude unknown human labels from judged denominators and report coverage; never treat as Low.',missing='Abstain on unverified identity or unsourced description. Report coverage and relevant-company capture including abstentions.',comparators='Frozen keyword score and threshold; always-review baseline. Keyword binary metrics and ranking only, no invented three-class predictions.',sampling='Report source strata and balanced sample. No live-population claim; any weighted archive estimate requires explicit eligible counts and sampling fractions.',uncertainty='Small denominators, single reviewer and prior analyst design exposure; no confident superiority claim.'),input_sha256={p:b.sha(R/p) for p in [data,frame,reg,inv,*packets,'scripts/freeze_h10_review.py']},protected_keys=sorted(protected),prior_ids=sorted(prior),python=platform.python_version(),sklearn=sklearn.__version__,test_predictions_generated=False,deployed=False)
 b.save(O/'protocol.json',protocol);b.save(O/'selection.json',dict(snapshot_generated_at=b.read(R/frame)['snapshot_generated_at'],window=b.read(R/frame)['window'],eligible_counts=counts,excluded_prior_ids=excluded,records=selected))
 print('Eligible',counts)
 for x in selected:print(x['review_id'],x['source_group'],x['company'],json.dumps(x['source_urls']))
if __name__=='__main__':main()
