"""Reproduce frozen H8 selection; refuses to overwrite outputs. No model scoring."""
import sys,json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[2];sys.path.insert(0,str(root/'research/scripts'))
from prepare_development_expansion import keys
r=root/'research';load=lambda p:json.loads((r/p).read_text());sha=lambda p:hashlib.sha256((r/p).read_bytes()).hexdigest()
registry='outputs/final_test_boundary_2026-10-06/registry.json';paths=['outputs/final_review_2026-10-09/review-packet.json','outputs/unum_fresh_review_2026-10-13/review-packet.json','outputs/screening_development_2026-10-14/development-packet.json','outputs/development_expansion_2026-10-14/review-packet.json']
protected={tuple(k) for x in load(registry)['records'] for k in x['identity_keys']};priorids=set()
for p in paths:
 for row in load(p)['records']:protected.update(keys(row));priorids.add(row.get('stable_company_id',row.get('company_id')))
framepath='outputs/final_review_2026-10-09/selection.json';frame=load(framepath);eligible=[];excluded=[]
for row in frame['reconciled_candidates']:
 if row['stable_company_id'] in priorids or keys(row)&protected:
  excluded.append(row['stable_company_id']);continue
 row={**row,'selection_order':hashlib.sha256(('h8-20261014-v1|'+row['stable_company_id']).encode()).hexdigest()};eligible.append(row)
selected=[];counts={}
for lane in ['SEC-containing','news-only']:
 pool=sorted([x for x in eligible if x['source_group']==lane],key=lambda x:x['selection_order']);counts[lane]=len(pool);selected+=pool[:15]
selected.sort(key=lambda x:x['selection_order'])
for i,row in enumerate(selected,1):row['review_id']=f'H8-{i:03}'
assert len(selected)==30
out=r/'outputs/h8_blind_review_2026-10-14';out.mkdir(exist_ok=False)
protocol={'version':'h8-blind-applicability-v1','created_on':'2026-10-14','method_commit':'ce10ce07f25e547c99f1f67016f817ab92973730','sample_size':30,'per_source':15,'selection_seed':'h8-20261014-v1','frame':'Previously reconciled October 9 archive, not newly collected October 14 funding. Unseen to prior human review/training; not a prospective temporal test.','frozen_artifacts_sha256':{p:sha(p) for p in ['config/unum_applicability_d7_v0_5.json','config/life_health_thesis.json','outputs/d7_applicability_comparison_2026-10-14/model.json','scripts/compare_d7_applicability.py']},'protected_input_sha256':{p:sha(p) for p in paths+[registry,framepath]},'selection_policy':'Exclude prior reviewed/training identities using names, aliases, SEC CIKs, domains and URLs, then take 15 smallest salted SHA256 IDs per source. No relevance filtering, score-based selection or substitution for low relevance or missing descriptions.','enrichment_policy':'Concise primary-company website or LinkedIn paraphrases; preserve unknown identities and missing descriptions. No inferred product claims from broad SEC industry codes. Identity overlap discovered after enrichment is flagged and excluded from test without replacement.','prediction_policy':'Do not run or reveal predictions until human labels are frozen. Frozen final D7 model and both keyword definitions only; no fitting, threshold search or rule revisions using H8.','reviewer_policy':'Single reviewer; High/Medium/Low/Unknown organizational applicability. Strategic priority optional, separate; private notes excluded from model inputs.','metrics_policy':{'positive':['High','Medium'],'negative':['Low'],'unknown':'Exclude unknown human labels from relevance denominators; report count and coverage by source. Never treat unknown as Low.','missing_description':'Model abstains; report evidence coverage separately. Primary classification and ranking metrics conditional on sourced description plus known human label; also report fraction of all human positives retrieved including abstentions.','classification':['precision','recall','f1','confusion_counts'],'ranking':['P@5','R@5','NDCG@5','P@10','R@10','NDCG@10'],'ties':'Expected tie credit; graded gain High=3, Medium=1, Low=0.','source_balance':'Primary report each stratum separately and balanced 30-company sample. Any archive-population pooled classification estimate must use inverse sampling weights N_source/15; label-conditioned coverage must be stated. Do not call balanced-sample metrics live population precision.','uncertainty':'Report small denominators and uncertainty; no significance or improvement claim from a small convenience archive alone.'},'scope':'Use frozen unum-applicability-d7-0.5 definition. Funding eligibility remains separate.','all_previous_outputs_immutable':True}
(out/'protocol.json').write_text(json.dumps(protocol,indent=2)+'\n');(out/'selection.json').write_text(json.dumps({'version':protocol['version'],'snapshot_generated_at':frame['snapshot_generated_at'],'sampling_window':frame['window'],'eligible_counts':counts,'excluded_prior_ids':excluded,'records':selected},indent=2)+'\n')
print('Counts',counts)
for row in selected:print(row['review_id'],row['source_group'],row['company'])
