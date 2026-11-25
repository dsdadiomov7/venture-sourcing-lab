"""Validate a D8 export and prepare a versioned D7+D8 development dataset."""
import argparse,json,hashlib,collections
from pathlib import Path
from prepare_development_expansion import keys
R=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text())
def save(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
def main(source):
 out=R/'outputs/d8_labels_2026-10-19';combined=R/'outputs/development36_2026-10-19'
 if out.exists() or combined.exists():raise SystemExit('Preserve existing imports.')
 before={p:sha(p) for p in R.rglob('*') if p.is_file() and '__pycache__' not in str(p)}
 packetpath=R/'outputs/reuse_review_2026-10-19/review-packet.json';packet=read(packetpath);v=read(source);mapping=read(R/'outputs/reuse_review_2026-10-19/identity-map.json')['records'];imap={r['review_id']:r for r in mapping}
 assert v['version']==packet['version'] and v['packet_sha256']==sha(packetpath) and v['purpose']==packet['purpose'];by={r['review_id']:r for r in v['records']};assert len(by)==len(v['records'])==len(packet['records'])==12
 for r in packet['records']:
  x=by[r['review_id']];assert x['company']==r['company'];assert x['public_fit'] in ['High','Medium','Low','Unknown'];assert x['strategic_priority'] in ['High','Medium','Low','Unknown',None];assert x['reviewer_note'] is None or isinstance(x['reviewer_note'],str)
 assert all(r['public_fit']!='Unknown' for r in v['records'])
 v.update(labels_frozen=True,received_on='2026-10-19',reviewer_count=1,source_sha256=sha(source),policy='Ratings and notes retained exactly. Notes are reviewer judgments, not verified company or legal facts; excluded from modeling.')
 old={}
 for path in ['outputs/unum_calibration_labels_2026-10-13/labels.json','outputs/screening_development_labels_2026-10-14/labels.json']:
  for r in read(R/path)['records']:old[r['review_id']]=r.get('public_fit',r.get('relevance'))
 changes=[{'company':r['company'],'review_id':r['review_id'],'prior_review_id':imap[r['review_id']]['prior_review_id'],'previous_label':old[imap[r['review_id']]['prior_review_id']],'current_label':r['public_fit']} for r in v['records'] if old[imap[r['review_id']]['prior_review_id']]!=r['public_fit']]
 d7=read(R/'outputs/d7_structured_evidence_2026-10-16/dataset.json')['records'];orig=read(R/'outputs/development_expansion_2026-10-14/review-packet.json')['records'];ok={r['review_id']:keys(r) for r in orig};protected=set()
 for name in ['final_review_2026-10-09','unum_fresh_review_2026-10-13','h8_blind_review_2026-10-14']:
  for r in read(R/f'outputs/{name}/review-packet.json')['records']:protected.update(keys(r))
 rows=[];seen=set()
 for r in d7:
  k=ok[r['review_id']];assert not k&protected and not k&seen;seen.update(k)
  rows.append({'review_id':r['review_id'],'company':r['company'],'group_id':r['stable_company_id'],'batch':'D7','original_description':r['original_description'],'structured_description':r['model_input_text'],'applicability':r['reviewer_applicability'],'description_source_url':r['description_source_url'],'description_checked_on':r['source_accessed_on'],'identity_keys':sorted(k)})
 for r in packet['records']:
  m=imap[r['review_id']];k={tuple(x) for x in m['identity_keys']};assert not k&protected and not k&seen;seen.update(k)
  description=r['company']+' provides '+r['product'][0].lower()+r['product'][1:]+' Customers: '+r['customer']+' '+r['workflow']
  # No implied rating, suggested Unum use, or reviewer notes in either representation.
  rows.append({'review_id':r['review_id'],'company':r['company'],'group_id':'reuse:'+m['prior_review_id'],'batch':'D8','original_description':description,'structured_description':'Product: '+r['product']+'\nCustomer segment: '+r['customer']+'\nWorkflow: '+r['workflow'],'applicability':by[r['review_id']]['public_fit'],'description_source_url':r['description_source_url'],'description_checked_on':r['checked_on'],'prior_review_id':m['prior_review_id'],'identity_keys':m['identity_keys']})
 assert len(rows)==36
 counts=dict(collections.Counter(r['applicability'] for r in rows));audit={'records':12,'labels':dict(collections.Counter(r['public_fit'] for r in v['records'])),'changes_from_prior_review':changes,'private_notes_excluded_from_training':True,'protected_test_overlap':0,'duplicate_identity_overlap':0,'combined_n':36,'combined_labels':counts,'training_performed':False,'caveats':['Potential Unum workflows in notes are hypotheses, not independently verified product capabilities.','Ratings reflect one reviewer; refreshed evidence and scope can change judgments.','D8 narrative is assembled from refreshed fields, not the older U4/D6 prose; batch/style effects remain.','Do not duplicate these identities using older labels. H8/F1/U5 remain reserved.']}
 out.mkdir();combined.mkdir();save(out/'labels.json',v);save(out/'review-audit.json',audit)
 save(combined/'dataset.json',{'version':'development36-v1','purpose':'development_only','input_fields':['original_description','structured_description'],'target':'applicability','notes_excluded':True,'labels_policy':'High/Medium positive; Low negative. Grades remain separate for ranking.','records':rows})
 (combined/'README.md').write_text('''# Development dataset: 36 companies

24 D7 companies plus 12 newly reconciled D8 identities. Labels: 10 High, 11 Medium, 15 Low (21 binary positives). One current row per identity; old U4/D6 labels remain in their original files. Reviewer notes, strategic priority and relationship details are excluded from this dataset.

Use only original_description OR structured_description as text input. Applicability is the target; never flatten the full row into features. Company/source/identity metadata is for traceability and grouping, not predictors. D8 original_description is a narrative assembled from the refreshed product/customer/workflow fields, not a historical source snapshot. This difference can introduce batch/style effects.

Identity checks found no stored-key overlaps within these 36 or with F1/U5/H8. No model has been trained on this version. Future comparison must use fixed company-grouped development splits and fit preprocessing within folds. Any selection or tuning remains development-only. More rows and changed descriptions mean results cannot be interpreted as a controlled before/after model improvement over D7. H8 errors informed later development; do not reuse H8 as an independent test of a revised model.

User notes mentioning legal concerns or proposed underwriting/claims/Colonial Life uses are not verified legal conclusions or product facts. They remain in the private labels file only. New labels are preserved as submitted without claiming inter-rater reliability.
''')
 save(combined/'provenance.json',{'source_sha256':{'d7_structured_dataset':sha(R/'outputs/d7_structured_evidence_2026-10-16/dataset.json'),'d8_packet':sha(packetpath),'d8_frozen_labels':sha(out/'labels.json')},'script_sha256':sha(Path(__file__)),'validation':audit})
 assert all(sha(p)==h for p,h in before.items())
 for directory in [out,combined]:save(directory/'manifest.json',{'files_sha256':{p.name:sha(p) for p in directory.iterdir()},'prior_files_unchanged':len(before)})
 print(json.dumps(audit))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('answers',type=Path);main(p.parse_args().answers)
