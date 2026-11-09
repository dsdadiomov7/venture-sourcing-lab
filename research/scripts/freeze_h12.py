"""Freeze H12 candidate, comparators and source-balanced unseen archive selection."""
import json,hashlib,platform
from pathlib import Path
import numpy as np
from scipy.sparse import hstack,csr_matrix
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from compare_operating68 import features,PATTERNS
from prepare_development_expansion import keys
R=Path(__file__).resolve().parents[1];O=R/'outputs/h12_review_2026-11-09'
def read(p):return json.loads((R/p).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(O/n).write_text(json.dumps(v,separators=(',',':'))+'\n')
def main():
 if O.exists():raise ValueError('Preserve frozen output')
 data='outputs/development68_setup_2026-11-09/operating-dataset.json';frame='outputs/final_review_2026-10-09/selection.json';prior=read('outputs/h10_review_2026-11-09/protocol.json');protected=set(map(tuple,prior['protected_keys']));priorids=set(prior['prior_ids'])
 packets=['outputs/h10_deep_review_2026-11-09/review-packet.json','outputs/d11_entity_workflow_review_2026-11-09/review-packet.json',data]
 for p in packets:
  for x in read(p)['records']:
   protected.update(keys({**x,'source_urls':x.get('source_urls',[]),'features':x.get('features',{})}));protected.update(map(tuple,x.get('identity_keys',[])));priorids.update(x[k] for k in ['stable_company_id','company_id','group_id'] if x.get(k))
 eligible=[]
 for x in read(frame)['reconciled_candidates']:
  if x['stable_company_id'] in priorids or keys(x)&protected:continue
  eligible.append(dict(x,selection_order=hashlib.sha256(('h12-20261109-v1|'+x['stable_company_id']).encode()).hexdigest()))
 selected=[];counts={}
 for lane in ['SEC-containing','news-only']:
  pool=sorted([x for x in eligible if x['source_group']==lane],key=lambda x:x['selection_order']);counts[lane]=len(pool);selected+=pool[:15]
 selected.sort(key=lambda x:x['selection_order'])
 for i,x in enumerate(selected,1):x['review_id']=f'H12-{i:03}'
 assert len(selected)==30
 rows=read(data)['records'];assert len(rows)==68;v=TfidfVectorizer(stop_words='english',strip_accents='unicode',sublinear_tf=True,ngram_range=(1,2));xx=v.fit_transform([x['evidence_description'] for x in rows]);indicator=np.array([features(x['evidence_description']) for x in rows]);O.mkdir()
 for name,weight in [('candidate',.25),('baseline',0)]:
  a=hstack([xx,csr_matrix(weight*indicator)]) if weight else xx;c=LogisticRegression(C=1,class_weight='balanced',solver='lbfgs',max_iter=2000,random_state=20261021).fit(a,[x['applicability'] for x in rows]);model=dict(training_n=68,training_sha256=sha(R/data),vectorizer={'stop_words':'english','strip_accents':'unicode','sublinear_tf':True,'ngram_range':[1,2]},vocabulary={k:int(i) for k,i in v.vocabulary_.items()},idf=v.idf_.tolist(),classes=c.classes_.tolist(),coefficients=c.coef_.tolist(),intercept=c.intercept_.tolist(),indicator_patterns=PATTERNS if weight else {},indicator_order=list(PATTERNS) if weight else [],indicator_weight=weight,classifier={'C':1,'class_weight':'balanced','solver':'lbfgs','max_iter':2000,'random_state':20261021});assert np.allclose(a@np.array(model['coefficients']).T+np.array(model['intercept']),c.decision_function(a));save(name+'-model.json',model)
 save('keyword-baseline.json',read('outputs/h10_review_2026-11-09/keyword-baseline.json'))
 save('protocol.json',dict(version='h12-unseen-review-v1',created_on='2026-11-09',purpose='New-company evaluation from October archive, not prospective funding test.',candidate='TFIDF LR plus fixed quarter-weight indicators; trained on all 68 operating development companies.',comparators='Same-data TFIDF LR baseline; frozen keyword v0.5 score/threshold; unranked reference.',frozen_hashes={n:sha(O/n) for n in ['candidate-model.json','baseline-model.json','keyword-baseline.json']},selection='Lowest salted SHA256 after exclusions; 15 SEC-containing and 15 news-only. No model or relevance selection. Preserve missing evidence, no substitutions. Exclude discovered identity overlap without replacement.',eligible_counts=counts,frame_note='October 9 archive window July 12–October 9, 2026. Not newly raised November deals; source balance is not population prevalence.',enrichment='Exact entity search plus official company pages; SEC filings for issuer/vehicle structure; LinkedIn and identified secondary sources as fallback. Keep unresolved facts unknown. Recheck known aliases and affiliations against protected identities.',rubric='Operating applicability: High direct insurance/benefits or strong organizational fit; Medium plausible transferable workflow requiring validation; Low evidence sufficient but no fit; Unknown insufficient evidence. Keep funding eligibility and strategic notes separate.',fund_policy='Verified investment vehicles get a separate fund-interest rating, no operating label and no company-model score. Report count and manual routing coverage; no claim of automatic routing accuracy. Unknown identities remain unresolved, not presumed funds.',evaluation='Primary paired comparison: three-class macro F1 and P/R/NDCG@10/20 on known-label sourced operating cases. Report binary precision/recall, confusion matrices, source strata and all missing/routed counts. Omit K if pool<K. Grades0/1/3, expected tie credit. Ranking P(Medium)+3P(High); classification argmax, Medium/High relevant. No uncertainty cutoff. Report total sample, eligible denominator and abstentions explicitly.',prediction_policy='Do not score H12 until review answers are validated and frozen. No label-driven enrichment, refitting or threshold tuning after labels. Preserve first evaluation. No training on H12.',limitations=['Small sample, single reviewer, archive sample, later company descriptions may postdate archive events.','Selection design follows earlier studies; unseen identities do not imply untouched analyst decisions.','Manual fund routing evaluates a curated operating subset, not raw-feed end-to-end performance.'],protected_keys=sorted(protected),prior_ids=sorted(priorids),input_sha256={p:sha(R/p) for p in [data,frame,*packets[:-1],'scripts/freeze_h12.py','scripts/compare_operating68.py']},test_predictions_generated=False,deployed=False,python=platform.python_version()))
 save('selection.json',dict(snapshot_generated_at=read(frame)['snapshot_generated_at'],eligible_counts=counts,records=selected))
 for x in selected:print(x['review_id'],x['company'],x['source_group'],json.dumps(x['source_urls']))
if __name__=='__main__':main()
