"""Create targeted development examples, not a performance test or funding shortlist."""
import json,hashlib,re
from pathlib import Path
from prepare_development_expansion import keys
R=Path(__file__).resolve().parents[1];O=R/'outputs/d13_workflow_review_2026-11-11'
D=[
('Cocoon','https://www.cocoon.com/product/claims',['Employer HR teams and employees taking leave.','Leave-benefit claims software.','Identifies applicable state and insurance benefits, fills claims information from HR systems and tracks forms, timelines and status.','Employee leave and benefits administration.']),
('Tractable','https://tractable.ai/',['Auto insurers and vehicle-repair businesses.','AI image-based vehicle damage assessment.','Analyzes vehicle images to estimate damage and support repair and motor-claims appraisal.','Automotive insurance and repairs.']),
('Noyo','https://noyo.com/os',['Benefits software providers, brokers and insurance carriers.','Benefits enrollment and data-reconciliation infrastructure.','Connects benefits systems to carriers, configures plans, transmits enrollment changes and identifies mismatches.','Employee benefits administration.']),
('Abridge','https://www.abridge.com/',['Clinicians, nursing teams and healthcare organizations.','AI clinical-documentation software.','Turns clinical conversations into draft documentation and supports downstream clinical and revenue-cycle work.','Healthcare-provider documentation.']),
('EvolutionIQ','https://www.evolutioniq.com/',['Insurance claims teams.','AI claims guidance and medical-information tools.','Helps claims staff review medical information and prioritize disability and injury claims work along a claimant’s recovery journey.','Disability and injury claims management.']),
('Vanta','https://www.vanta.com/',['Security, compliance and risk teams.','Compliance and trust-management software.','Automates evidence collection, monitors controls and supports security questionnaires, vendor-risk reviews and audits.','Cross-industry security and compliance operations.']),
('Tilt','https://hellotilt.com/platform/',['HR teams managing employee leave.','Leave-management software and support.','Coordinates leave workflows, provides compliance assistance and reports leave trends and case information.','Employee leave administration.']),
('Akur8','https://www.akur8.com/',['Property and casualty insurance actuaries.','Actuarial pricing and reserving software.','Supports risk modeling, insurance pricing and reserve analysis with transparent models and workflow automation.','Property and casualty insurance.']),
('Anterior','https://www.anterior.com/',['Health plans and clinical review teams.','AI clinical and administrative workflow system.','Supports prior authorization, case management and payment integrity by assembling evidence from charts, claims and policy criteria for review.','Health-plan operations.']),
('Ramp','https://ramp.com/',['Finance and accounting teams.','Spend-management, expense and accounts-payable software.','Coordinates purchasing approvals, receipts, bill payments and accounting workflows.','Cross-industry corporate finance operations.']),
('Sparrow','https://sparrow.com/',['Employers and employees navigating leave.','Leave-management technology and service.','Coordinates leave plans, filings and notices, payroll calculations and employee support.','Employee leave and benefits administration.']),
('Tennr','https://www.tennr.com/',['Healthcare-provider administrative teams.','AI patient-intake and referral workflow software.','Processes referrals and faxes, gathers records and coordinates eligibility checks and patient or payer communications to move patients into care.','Healthcare-provider administration.'])]
def save(n,x):(O/n).write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def main():
 if O.exists():raise ValueError('Preserve existing development packet')
 protected=set(map(tuple,json.loads((R/'outputs/h12_review_2026-11-09/protocol.json').read_text())['protected_keys']))
 for r in json.loads((R/'outputs/h12_review_2026-11-09/review-packet.json').read_text())['records']:protected.update(map(tuple,r['identity_keys']))
 rows=[];seen=set()
 for i,(name,url,f) in enumerate(D,1):
  aliases={'Noyo':['ThreeFlow'],'EvolutionIQ':['CCC Intelligent Solutions'],'Sparrow':['TrySparrow']}.get(name,[])
  r=dict(review_id=f'D13-{i:03}',company=name,aliases=[name,*aliases],source_urls=[url],additional_source_urls=[],evidence_fields=dict(zip(['Customer','Product','Workflow','Market'],f)),checked_on='2026-11-11',source_group='targeted-development',evidence_note='Company-advertised capabilities; performance claims not independently verified. Funding stage and current raise are not assessed.')
  if name=='Noyo':r['additional_source_urls']=['https://www.threeflow.com/noyo-joins-threeflow'];r['evidence_note']+=' Noyo and ThreeFlow announced joining forces; treated as one affiliated example.'
  if name=='EvolutionIQ':r['additional_source_urls']=['https://www.sec.gov/Archives/edgar/data/1818201/000095017025101006/cccs-20250630.htm'];r['evidence_note']+=' CCC reported acquiring EvolutionIQ in January 2025. Included as a workflow example, not an independent startup investment prospect.'
  kk=keys({**r,'additional_source_urls':[url]});assert not kk&protected,(name,kk&protected);assert not kk&seen,(name,kk&seen);seen.update(kk)
  r.update(identity_keys=sorted(kk),evidence_description=' '.join(k+': '+v for k,v in r['evidence_fields'].items()),capability_fit=None,strategic_priority=None,reviewer_note=None,training_eligible=False)
  rows.append(r)
 packet=dict(version='d13-workflow-development-v1',created_on='2026-11-11',purpose='Targeted development only; not an unseen or representative test',labels_frozen=False,records=rows,model_input_allowlist=['evidence_description'],label_contract=dict(capability_fit='High: clear direct life/disability/benefits or insurance back-office use; Medium: plausible transferable use needing validation; Low: no meaningful workflow fit; Unknown: evidence insufficient.',strategic_priority='High: would actively explore for Unum; Medium: worth exploring with reservations; Low: would not prioritize; Unknown: cannot assess. Existing solutions or partnerships may affect this answer.',notes='Optional rationale; reviewer hypotheses are not verified product facts and never model input.'),test_boundary='H12 and all prior tests remain untouched. D13 labels may support later development after validation, never independent performance claims.',selection='Twelve purposively selected new identity groups spanning leave, benefits data, claims, health-plan operations and adjacent workflows. No preassigned relevance labels; mixed order. Not a funding-stage-qualified shortlist.')
 packet['packet_sha256']=hashlib.sha256(json.dumps(packet,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest();O.mkdir();save('review-packet.json',packet)
 template=(R/'scripts/d13_review_template.html').read_text();(O/'review.html').write_text(template.replace('__PACKET__',json.dumps(packet,ensure_ascii=False).replace('<','\\u003c')))
 save('validation.json',dict(records=12,protected_identity_matches=0,within_batch_identity_matches=0,labels_blank=True,predictions_generated=False,training_performed=False,h12_modified=False))
 print('Created 12 unlabelled targeted development examples')
if __name__=='__main__':main()
