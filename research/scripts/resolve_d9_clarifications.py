"""Apply the reviewer's explicit D9 correction without altering original submissions."""
import json,hashlib,collections,copy
from pathlib import Path
from prepare_development_expansion import keys
R=Path(__file__).resolve().parents[1]
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def run():
 out=R/'outputs/d9_labels_2026-11-06_revision2';dest=R/'outputs/development48_2026-11-06'
 if out.exists() or dest.exists():raise ValueError('Preserve existing versions.')
 prior=R/'outputs/d9_labels_2026-11-06/labels.json';data=R/'outputs/development46_2026-11-06/dataset.json';packetpath=R/'outputs/d9_reuse_review_2026-11-06/review-packet.json';mappingpath=R/'outputs/d9_reuse_review_2026-11-06/identity-map.json';inputs=[prior,data,packetpath,mappingpath]
 before={str(p.relative_to(R)):sha(p) for p in inputs};labels=copy.deepcopy(read(prior));by={r['review_id']:r for r in labels['records']};assert by['D9-011']['public_fit']=='Low' and by['D9-012']['public_fit']=='Low'
 by['D9-012']['public_fit']='Medium'
 clarification={'received_on':'2026-11-06','reviewer_message':'nope both are correct. Neuralkart was healthcare focuysed but bump it up to meduim','decisions':[{'review_id':'D9-011','company':'Mezisa Systems Inc.','previous_label':'Low','confirmed_label':'Low','status':'reviewer_confirmed'},{'review_id':'D9-012','company':'NeuralKart','previous_label':'Low','confirmed_label':'Medium','status':'reviewer_revised'}],'policy':'Explicit human clarification resolves training holds. Original notes and strategic_priority remain unchanged; only NeuralKart public_fit changes. Notes and clarification are not product facts or model inputs. No geography or sector fact is inferred from reviewer confirmation.'}
 labels.update(revision=2,labels_frozen=True,freeze_scope='All 12 D9 applicability labels confirmed; no outstanding holds.',prior_labels_sha256=sha(prior),clarification=clarification)
 packet={r['review_id']:r for r in read(packetpath)['records']};mapping={r['review_id']:r for r in read(mappingpath)['records']};rows=copy.deepcopy(read(data)['records']);seen=set(tuple(k) for r in rows for k in r['identity_keys']);protected=set()
 for name in ['final_review_2026-10-09','unum_fresh_review_2026-10-13','h8_blind_review_2026-10-14']:
  p=R/f'outputs/{name}/review-packet.json';before[str(p.relative_to(R))]=sha(p)
  for r in read(p)['records']:protected.update(keys(r))
 for rid in ['D9-011','D9-012']:
  r=packet[rid];m=mapping[rid];kk=set(map(tuple,m['identity_keys']));assert not kk&seen and not kk&protected;seen.update(kk)
  rows.append(dict(review_id=rid,company=r['company'],group_id='reuse-group:'+m['prior_group_id'],batch='D9',original_description=r['company']+' provides '+r['product'][0].lower()+r['product'][1:]+' Customers: '+r['customer']+' '+r['workflow'],structured_description='Product: '+r['product']+'\nCustomer segment: '+r['customer']+'\nWorkflow: '+r['workflow'],applicability=by[rid]['public_fit'],description_source_url=r['description_source_url'],description_checked_on=r['checked_on'],identity_keys=m['identity_keys'],prior_group_id=m['prior_group_id']))
 assert len(rows)==len({r['review_id'] for r in rows})==len({r['group_id'] for r in rows})==48
 counts=dict(collections.Counter(r['applicability'] for r in rows));assert counts=={'High':12,'Medium':17,'Low':19};assert rows[:46]==read(data)['records']
 for r in rows:assert not set(map(tuple,r['identity_keys']))&protected
 for r in labels['records']:
  old=next(x for x in read(prior)['records'] if x['review_id']==r['review_id']);expected=copy.deepcopy(old)
  if r['review_id']=='D9-012':expected['public_fit']='Medium'
  assert r==expected
 out.mkdir();dest.mkdir();save(out/'labels.json',labels);save(out/'clarification.json',clarification)
 dataset=read(data);dataset.update(version='development48-v1',purpose='development_only',records=rows);save(dest/'dataset.json',dataset)
 audit=dict(eligible_records=48,label_counts=counts,d9_labels=dict(collections.Counter(r['public_fit'] for r in labels['records'])),pending_clarifications=0,prior_46_records_unchanged=True,protected_test_overlap=0,duplicate_identity_overlap=0,training_performed=False,website_changed=False)
 save(dest/'provenance.json',dict(input_sha256=before,labels_revision2_sha256=sha(out/'labels.json'),script_sha256=sha(Path(__file__)),validation=audit))
 (dest/'README.md').write_text('# Development dataset: 48 companies\n\n24 D7 + 12 D8 + 12 D9 companies. Labels: 12 High, 17 Medium, 19 Low. The reviewer confirmed Mezisa as Low and revised NeuralKart to Medium on November 6. Original D9 submission and 46-company interim dataset remain preserved. No clarification holds remain.\n\nOnly original_description or structured_description may be predictors. Strategic interest, reviewer notes, clarification text and metadata are excluded. NeuralKart strategic_priority remains its original submitted Low because only applicability was explicitly revised. Reviewer statements do not establish headquarters, geographic availability or product scope. Source descriptions were not rewritten to match labels.\n\nNo duplicate stored identities or F1/U5/H8 overlap. Prior 46 rows copied exactly. This selected, single-reviewer development dataset is not a new test set. Future comparisons require frozen company-grouped splits and training-only preprocessing and selection. No retraining or deployment has occurred.\n')
 assert all(sha(R/p)==h for p,h in before.items())
 for directory in [out,dest]:save(directory/'manifest.json',{'files_sha256':{p.name:sha(p) for p in directory.iterdir()}})
 print(json.dumps(audit))
if __name__=='__main__':run()
