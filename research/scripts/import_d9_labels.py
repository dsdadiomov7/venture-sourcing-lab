"""Validate D9 submission, preserve every label, exclude unresolved rationale conflicts."""
import argparse,json,hashlib,collections
from pathlib import Path
from prepare_development_expansion import keys
R=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def save(p,x):p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
PENDING={
'D9-011':{'reason':'Review rationale says not US based, but reviewed primary source does not establish headquarters or US-market eligibility. Retain Low unchanged; ask whether it remains Low on product/workflow grounds.','source_url':'https://mezisa.com/','source_checked_on':'2026-11-06','source_reference':'turn249view0'},
'D9-012':{'reason':'Review rationale describes P&C-only applicability; company website also lists health and life insurance for InsureMind. Company claims do not prove fit; ask reviewer to confirm or revise Low with this distinction.','source_url':'https://www.neuralkart.com/','source_checked_on':'2026-11-06','source_reference':'turn249view1'}}
def run(source):
 out=R/'outputs/d9_labels_2026-11-06';combined=R/'outputs/development46_2026-11-06'
 if out.exists() or combined.exists():raise ValueError('Preserve previous imports.')
 packetpath=R/'outputs/d9_reuse_review_2026-11-06/review-packet.json';mappath=R/'outputs/d9_reuse_review_2026-11-06/identity-map.json';basepath=R/'outputs/development36_2026-10-19/dataset.json';inventorypath=R/'outputs/label_reuse_audit_2026-10-19/inventory.json'
 packet=read(packetpath);v=read(source);mapping={x['review_id']:x for x in read(mappath)['records']};base=read(basepath);inventory=read(inventorypath);historic={(x['batch'],x['review_id']):x for x in inventory['review_rows']}
 assert v['version']==packet['version'] and v['packet_sha256']==sha(packetpath) and v['purpose']==packet['purpose'];by={x['review_id']:x for x in v['records']};assert len(v['records'])==len(by)==len(packet['records'])==12;assert set(by)=={r['review_id'] for r in packet['records']}
 for r in packet['records']:
  a=by[r['review_id']];assert a['company']==r['company'];assert a['public_fit'] in ['High','Medium','Low','Unknown'];assert a['strategic_priority'] in ['High','Medium','Low','Unknown',None];assert a['reviewer_note'] is None or isinstance(a['reviewer_note'],str)
 protected=set();paths=[packetpath,mappath,basepath,inventorypath]
 for name in ['final_review_2026-10-09','unum_fresh_review_2026-10-13','h8_blind_review_2026-10-14']:
  p=R/f'outputs/{name}/review-packet.json';paths.append(p)
  for r in read(p)['records']:protected.update(keys(r))
 before={str(p.relative_to(R)):sha(p) for p in paths};rows=list(base['records']);seen=set()
 for r in rows:
  kk=set(map(tuple,r['identity_keys']));assert not kk&seen and not kk&protected;seen.update(kk)
 auditrows=[];pending=[]
 for r in packet['records']:
  rid=r['review_id'];a=by[rid];m=mapping[rid];kk=set(map(tuple,m['identity_keys']));assert not kk&protected and not kk&seen;seen.update(kk)
  histories=[dict(batch=h['batch'],review_id=h['review_id'],rating=historic[(h['batch'],h['review_id'])]['saved_rating']) for h in m['prior_reviews']]
  status='pending_clarification' if rid in PENDING else ('unknown_excluded' if a['public_fit']=='Unknown' else 'eligible')
  auditrows.append(dict(review_id=rid,company=r['company'],submitted_label=a['public_fit'],training_status=status,historical_ratings=histories))
  if status!='eligible':pending.append(dict(review_id=rid,company=r['company'],submitted_label=a['public_fit'],**PENDING.get(rid,{'reason':'Unknown is not a supervised negative.'})));continue
  rows.append(dict(review_id=rid,company=r['company'],group_id='reuse-group:'+m['prior_group_id'],batch='D9',original_description=r['company']+' provides '+r['product'][0].lower()+r['product'][1:]+' Customers: '+r['customer']+' '+r['workflow'],structured_description='Product: '+r['product']+'\nCustomer segment: '+r['customer']+'\nWorkflow: '+r['workflow'],applicability=a['public_fit'],description_source_url=r['description_source_url'],description_checked_on=r['checked_on'],identity_keys=m['identity_keys'],prior_group_id=m['prior_group_id']))
 assert len(rows)==46 and len({r['group_id'] for r in rows})==46;counts=dict(collections.Counter(r['applicability'] for r in rows));assert counts=={'High':12,'Medium':16,'Low':18}
 out.mkdir();combined.mkdir();submitted=dict(v);submitted.update(labels_frozen=True,freeze_scope='Submitted ratings preserved; two rows pending training-eligibility clarification, not adjudicated.',received_on='2026-11-06',reviewer_count=1,source_sha256=sha(source),policy='No rating changed or inferred. Private notes and strategic priority excluded from predictors; notes are reviewer judgments, not verified company facts.');save(out/'labels.json',submitted)
 audit=dict(submitted_records=12,submitted_counts=dict(collections.Counter(r['public_fit'] for r in v['records'])),eligible_new_records=10,pending_records=2,total_current_rubric_submitted=48,training_eligible_n=46,training_eligible_counts=counts,records=auditrows,clarification_queue=pending,protected_test_overlap=0,duplicate_identity_overlap=0,training_performed=False,note='Integral Low retained: described service is Germany-specific. Reviewer country rationale is not used as a factual headquarters field or a blanket US-only rule. Panora remains Medium as submitted; no geographic policy is inferred.');save(out/'review-audit.json',audit);save(out/'clarification-queue.json',{'records':pending})
 save(combined/'dataset.json',dict(version='development46-v1',purpose='development_only_pending_two_d9_clarifications',input_fields=['original_description','structured_description'],target='applicability',notes_excluded=True,labels_policy='High/Medium positive; Low negative. Preserve three-class labels for proposal metrics.',records=rows))
 (combined/'README.md').write_text('''# Development dataset: 46 eligible companies

24 D7 + 12 D8 + 10 D9 companies. Labels: 12 High, 16 Medium, 18 Low. All 12 D9 submitted ratings are preserved unchanged in the labels artifact; Mezisa and NeuralKart are held out of training pending clarification of their stated rationales. This is a data-quality hold, not an inferred new relevance label. There are 48 submitted current-rubric company ratings in total, of which 46 are currently eligible.

Only original_description or structured_description may be predictors. Reviewer notes, personal strategic priority, identities, IDs, source metadata and clarification status are not model inputs. No confidential-workflow hypotheses or unverified country claims are converted into product facts. Integral's described German-market service can constrain applicability; no universal US-only rule has been introduced.

Stored identity keys show no duplicate groups or F1/U5/H8 overlap. The prior 36 records are copied exactly. These selected, source-refreshed development examples are not a final test. Future training requires frozen company-grouped splits and fitting/selection within training folds. Comparisons across 36 and 46 companies alone cannot establish controlled improvement. One reviewer; no agreement or adjudication claims. No retraining or website change has occurred.
''')
 save(combined/'provenance.json',dict(input_sha256=before,submitted_answers_sha256=sha(source),script_sha256=sha(Path(__file__)),submitted_labels_sha256=sha(out/'labels.json'),pending_review_ids=list(PENDING),prior_records_copied_exactly=rows[:36]==base['records']))
 assert all(sha(R/p)==h for p,h in before.items());assert read(out/'labels.json')['records']==v['records']
 for d in [out,combined]:save(d/'manifest.json',{'files_sha256':{p.name:sha(p) for p in d.iterdir()}})
 print(json.dumps({k:audit[k] for k in ['submitted_counts','eligible_new_records','pending_records','training_eligible_n','training_eligible_counts','training_performed']}))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('answers',type=Path);run(p.parse_args().answers)
