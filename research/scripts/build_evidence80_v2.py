"""Separate public evidence, analyst hypotheses and labels without changing model text."""
import json,re,hashlib
from pathlib import Path
from collections import Counter
R=Path(__file__).resolve().parents[1];O=R/'outputs/evidence80_v2_2026-11-16'
def read(p):return json.loads((R/p).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(O/n).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n')
LABELS=['outputs/development_expansion_labels_2026-10-14_complete/labels.json','outputs/d8_labels_2026-10-19/labels.json','outputs/d9_labels_2026-11-06_revision2/labels.json','outputs/d11_labels_2026-11-09/frozen-labels.json','outputs/d13_setup_2026-11-11/frozen-labels.json']
SUPPLEMENTS={
'D13-006':dict(company='Vanta',status='documented_product_feature',documented_task='Vendor procurement intake, assessment and pre-approval risk review.',source_urls=['https://help.vanta.com/en/articles/13688317-managing-vendor-procurement'],unverified_application='Fit to Unum procurement requirements, integrations and existing tools is unverified.'),
'D11-012':dict(company='Rossum',status='vendor_reported_named_customer_case',documented_task='Medical-invoice extraction, validation and ERP posting for Trust, an accident-claims coordinator.',source_urls=['https://rossum.ai/customer-stories/trust/'],unverified_application='Life/disability claims adjudication and interpretation of medical evidence are not established by this invoice-processing case.'),
'D13-012':dict(company='Tennr',status='documented_provider_feature_transfer_unverified',documented_task='Provider-side referral processing, records retrieval, eligibility checks and prior authorization.',source_urls=['https://www.tennr.com/solutions/health-systems'],unverified_application='Application to a life/disability insurer claims operation remains a hypothesis.'),
'D7-008':dict(company='Pathwork',status='documented_underwriting_feature_transfer_unverified',documented_task='APS review, medical-record summarization and use of medical claims history for underwriting and distribution.',source_urls=['https://www.pathwork.com/ai-life-insurance-underwriting'],unverified_application='Claims-evidence processing or benefit determination is not established by underwriting use of claims-history data.')}
def main():
 if O.exists():raise ValueError('Preserve existing version')
 oldpath='outputs/development68_setup_2026-11-09/operating-dataset.json';newpath='outputs/d13_workflow_review_2026-11-11/review-packet.json';basepath='outputs/d13_setup_2026-11-11/dataset.json'
 sources={r['review_id']:r for r in read(oldpath)['records']+read(newpath)['records']};labels={};origins={}
 for p in LABELS:
  d=read(p)
  for a in d.get('records',d.get('answers',[])):labels[a['review_id']]=a;origins[a['review_id']]=p
 rows=[];features=[];targets=[];analyst=[]
 for x in read(basepath)['records']:
  rid=x['review_id'];s=sources[rid];a=labels[rid];text=x['evidence_description']
  matches=list(re.finditer(r'(?:^|\s)(Customer|Product|Workflow|Market):\s*',text));assert [m.group(1) for m in matches]==['Customer','Product','Workflow','Market'],rid
  fields={m.group(1).lower():text[m.end():matches[i+1].start() if i+1<len(matches) else len(text)].strip() for i,m in enumerate(matches)}
  urls=s.get('source_urls') or [s.get('description_source_url')];assert urls and all(isinstance(u,str) and u.startswith('https://') for u in urls)
  cap=a.get('capability_fit',a.get('public_fit'));priority=a.get('strategic_priority');assert cap==x['applicability'],(rid,cap,x['applicability'])
  assert priority in [None,'High','Medium','Low','Unknown']
  rows.append(dict(review_id=rid,company=x['company'],group_id=x['group_id'],documented_capability=dict(**fields,evidence_status='inherited_sourced_summary_not_freshly_reverified',source_urls=urls,additional_source_urls=s.get('additional_source_urls',[]),recorded_source_check_date=s.get('evidence_checked_on',s.get('description_checked_on',s.get('checked_on'))),source_record=oldpath if rid in {r['review_id'] for r in read(oldpath)['records']} else newpath),documented_inputs=None,documented_outputs=None,input_output_status='Not separately extracted and verified in this migration',deployment_at_unum=None,transfer_evidence_status='not_systematically_assessed',supplement_available=rid in SUPPLEMENTS))
  features.append(dict(review_id=rid,group_id=x['group_id'],evidence_description=text,input_sha256=hashlib.sha256(text.encode()).hexdigest()))
  targets.append(dict(review_id=rid,capability_fit=cap,strategic_priority=priority,priority_status='explicit_submitted_rating' if priority else 'not_collected_do_not_impute',source=origins[rid]))
  analyst.append(dict(review_id=rid,reviewer_note=a.get('reviewer_note',''),status='reviewer_judgment_not_vendor_fact',permitted_use='Qualitative review only; excluded from model input and automatic evidence extraction'))
 O.mkdir();save('evidence-register.json',dict(version='evidence80-v2',records=rows));save('model-inputs.json',dict(allowlist=['evidence_description'],records=features));save('targets.json',dict(records=targets));save('analyst-notes.json',dict(training_input_allowed=False,records=analyst));save('research-supplements.json',dict(checked_on='2026-11-16',selected_after_error_analysis=True,incorporated_into_model_inputs=False,records=[dict(review_id=k,**v) for k,v in SUPPLEMENTS.items()]))
 explicit=[x for x in targets if x['strategic_priority'] is not None]
 save('validation.json',dict(records=len(rows),capability_counts=dict(Counter(x['capability_fit'] for x in targets)),explicit_priority=len(explicit),missing_priority=len(targets)-len(explicit),target_disagreements=[x['review_id'] for x in explicit if x['capability_fit']!=x['strategic_priority']],all_capability_labels_unchanged=True,all_model_texts_byte_identical=True,source_urls_present=80,fresh_reverification_count=4,fully_freshly_reverified_dataset=False,labels_in_model_inputs=False,notes_in_model_inputs=False,hypotheses_in_model_inputs=False,missing_inputs_outputs=80,training_performed=False))
 save('provenance.json',dict(input_sha256={p:sha(R/p) for p in [oldpath,newpath,basepath,*LABELS,'scripts/build_evidence80_v2.py']},historical_tests_modified=False,prior_datasets_modified=False,live_site_modified=False))
 print(read(str((O/'validation.json').relative_to(R))))
if __name__=='__main__':main()
