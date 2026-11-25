"""Audit label reuse without pooling labels or modifying protected studies."""
import json,hashlib,collections,html
from pathlib import Path
from prepare_development_expansion import keys
R=Path(__file__).resolve().parents[1];O=R/'outputs/label_reuse_audit_2026-10-19'
def load(p):return json.loads((R/p).read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2)+'\n')
def main():
 if O.exists():raise SystemExit('Preserve existing audit.')
 sources={'legacy':'outputs/development_2026-10-06/development-dataset.json','U4':'outputs/unum_calibration_2026-10-13/review-packet.json','D6':'outputs/screening_development_2026-10-14/development-packet.json','D7':'outputs/development_expansion_2026-10-14/review-packet.json','F1':'outputs/final_review_2026-10-09/review-packet.json','U5':'outputs/unum_fresh_review_2026-10-13/review-packet.json','H8':'outputs/h8_blind_review_2026-10-14/review-packet.json'}
 labelpaths={'U4':'outputs/unum_calibration_labels_2026-10-13/labels.json','D6':'outputs/screening_development_labels_2026-10-14/labels.json','D7':'outputs/development_expansion_labels_2026-10-14_complete/labels.json'}
 before={p:sha(p) for p in R.rglob('*') if p.is_file() and '__pycache__' not in str(p)}
 packets={k:load(v)['records'] for k,v in sources.items()};protected={}
 for batch in ['F1','U5','H8']:
  for r in packets[batch]:
   for k in keys(r):protected.setdefault(k,set()).add(batch)
 labels={batch:{x['review_id']:x for x in load(path)['records']} for batch,path in labelpaths.items()}
 rows=[]
 for batch in ['legacy','U4','D6','D7']:
  for raw in packets[batch]:
   r=dict(raw)
   if batch=='U4':r['description_url']=r['description_source_url'];r['features']={'product_description':r['description']}
   rid=r['review_id'];lab=labels.get(batch,{}).get(rid,{});rating=lab.get('public_fit',lab.get('relevance',r.get('grade')))
   hits=sorted(set().union(*(protected[k] for k in keys(r) if k in protected))) if any(k in protected for k in keys(r)) else []
   status='eligible_current_development' if batch=='D7' else 'requires_current_rubric_review'
   if hits:status='exclude_protected_identity_overlap'
   rows.append({'batch':batch,'review_id':rid,'original_review_id':r.get('original_review_id'),'company':r['company'],'saved_rating':rating,'source_group':r.get('source_group',r.get('original_source_group')),'description_available':bool(r.get('features',{}).get('product_description','').strip()),'source_url':r.get('description_url'),'status':status,'protected_overlap_batches':hits,'identity_keys':sorted(keys(r))})
 # Connected components: U4 original IDs explicitly link its prior review; identity aliases/domains link additional duplicates.
 parent=list(range(len(rows)))
 def find(i):
  while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
  return i
 def union(a,b):parent[find(a)]=find(b)
 seen={}
 for i,r in enumerate(rows):
  ks=[tuple(k) for k in r['identity_keys']]+[('review_id',r['review_id'])]
  if r['original_review_id']:ks.append(('review_id',r['original_review_id']))
  for k in ks:
   if k in seen:union(i,seen[k])
   else:seen[k]=i
 groups=collections.defaultdict(list)
 for i,r in enumerate(rows):groups[find(i)].append(r)
 components=[]
 for n,items in enumerate(groups.values(),1):
  blocked=any(r['protected_overlap_batches'] for r in items);eligible=any(r['batch']=='D7' for r in items)
  state='exclude_protected_identity_overlap' if blocked else 'eligible_current_development' if eligible else 'requires_current_rubric_review'
  components.append({'group_id':f'REUSE-{n:03}','companies':sorted({r['company'] for r in items}),'members':[{'batch':r['batch'],'review_id':r['review_id'],'saved_rating':r['saved_rating']} for r in items],'status':state,'has_description':any(r['description_available'] for r in items)})
 counts=dict(collections.Counter(g['status'] for g in components));summary={'review_rows':len(rows),'identity_components':len(components),'component_status_counts':counts,'test_records_reserved':{b:len(packets[b]) for b in ['F1','U5','H8']},'new_labels_created':0,'training_performed':False,'legacy_U4_warning':'U4 re-rates existing companies; it is not 15 additional companies. Earlier R1/R2 have already been used as exploratory development, but their old-scope labels cannot be pooled automatically.','D6_warning':'8 mixed-semantics judgments need scope reconciliation; no automatic conversion from strategic interest to applicability.','identity_limit':'Conservative connected components from stored identifiers, aliases and source evidence. Not fresh legal-entity verification.'}
 O.mkdir();save(O/'inventory.json',{'input_sha256':{p:sha(R/p) for p in [*sources.values(),*labelpaths.values()]},'summary':summary,'review_rows':rows,'identity_components':components})
 conditional=[g for g in components if g['status']=='requires_current_rubric_review'];shortlist=[]
 for g in conditional:
  members=[r for r in rows if any(r['review_id']==m['review_id'] and r['batch']==m['batch'] for m in g['members'])]
  latest=next((r for b in ['D6','U4','legacy'] for r in members if r['batch']==b),members[0]);shortlist.append({'group_id':g['group_id'],'companies':g['companies'],'latest_review_batch':latest['batch'],'source_url':latest['source_url'],'description_available':g['has_description'],'required_action':'Confirm applicability under the current D7 rubric; verify product/customer/workflow evidence before any new training. Preserve historical label separately.','new_rating':None})
 save(O/'reuse_candidates.json',{'purpose':'Audit queue only, not new labels or training approval','records':shortlist})
 n=counts.get('eligible_current_development',0);potential=len(conditional)
 lines=['# Which earlier reviews can we reuse?','','October 19, 2026. Audit only; no ratings changed and no models trained.','',f'**{n} identity groups are ready under the current rubric. {potential} additional groups are conditional candidates, not training-ready labels.**','',f"The audit reconciled {len(rows)} development/calibration review rows into {len(components)} conservative identity groups. U4 repeats prior companies; the partial D7 submission and structured D7 dataset are versions of the same 24 companies, not extra samples.",'','| Collection | Rows | Reuse decision |','|---|---:|---|','| R1/R2 combined development | 100 | Prior development data; current-rubric review and evidence checks required |','| U4 use-case calibration | 15 | Re-ratings of prior companies; do not count as 15 new examples |','| D6 feedback | 8 | Reconcile mixed applicability/strategic-interest semantics |','| D7 complete review | 24 | Current-rubric development labels already used |','| F1 test | 50 | Reserve; do not train |','| U5 test | 50 | Reserve; do not train |','| H8 test | 30 | Reserve; do not train |','','The 198-entry historical boundary registry records prior exposure for sample selection. It is not 198 additional labels, nor a blanket prohibition on reusing established development companies. Completed test identities are checked separately. Any detected test overlap overrides reuse eligibility.','','## What this means for sample size','',f'Starting from {n} ready groups, reaching 100 would require {max(0,100-n)} additional usable current-rubric labels; reaching 150 would require {max(0,150-n)}. There are {potential} conditional existing groups that could reduce new-company sourcing, but each still needs reconciliation and usable evidence. These are planning counts, not guaranteed usable additions. Do not assume all will be relevant, adequately described or independently identifiable.','','## Gaps to fill before requesting more reviews','','1. Core insurance and benefits: all five current High labels are from targeted discovery. Add independently sourced SEC/news examples with verified customers and concrete insurance/benefits workflows; retain authentic Low labels in the same categories.','','2. Transferable corporate workflows: improve coverage of recruiting, engineering/data, financial analysis and operations. Record the supported workflow without inventing a Unum use case or automatically calling generic automation relevant.','','3. Difficult negatives: include AI/automation serving military or industrial hardware, hospitals, consumer products, lending and commercial-only niches. They should share vocabulary with positives; do not use blanket exclusion rules where a genuine relevant workflow exists.','','4. Customer evidence: only 9 of 24 D7 descriptions explicitly name a customer segment, and economic buyers remain unadjudicated. Capture product, customer segment and workflow from company sources with URLs and access dates before labeling.','','5. Label consistency: retain applicability separately from funding eligibility, buying priority, geography and existing internal alternatives. Unknown remains unknown. Do not infer new ratings from reviewer notes or retrospectively rewrite old scores.','','## Recommended next action','','Prepare a small, balanced reuse packet from the conditional queue, prioritizing D6/U4 companies with existing sourced descriptions and specific coverage gaps. Recheck evidence before asking for current-rubric confirmation. Preserve prior ratings privately for audit, but hide them in the review form to reduce anchoring. Do not send the entire queue for review or collect 100 new companies immediately.','','This audit itself requires no new review from you. The exact number of additional human judgments depends on which old companies survive identity/evidence checks and on how large a development set we choose. More labels are useful only if they improve coverage and consistency.','','## Research boundary','','The next model will be developed after seeing H8 errors. Preserve H8 as the first-model result; it cannot independently validate changes inspired by it. Keep F1/U5/H8 out of training and use a separate future test only if making a new improvement claim. All current findings remain exploratory and single-reviewer.']
 (O/'report.md').write_text('\n'.join(lines)+'\n');parts=[];table=False
 for line in lines:
  if line.startswith('|'):
   if line.startswith('|---'):continue
   if not table:parts.append('<table>');table=True
   parts.append('<tr>'+''.join('<td>'+html.escape(s.strip())+'</td>' for s in line.strip('|').split('|'))+'</tr>');continue
  if table:parts.append('</table>');table=False
  if line.startswith('# '):parts.append('<h1>'+html.escape(line[2:])+'</h1>')
  elif line.startswith('## '):parts.append('<h2>'+html.escape(line[3:])+'</h2>')
  elif line:parts.append('<p>'+html.escape(line.replace('**',''))+'</p>')
 (O/'report.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Label reuse audit</title><style>body{font:16px/1.6 system-ui;color:#193d32;background:#eef3f0}main{max-width:1000px;margin:30px auto;padding:30px;background:white}td{padding:10px;border-bottom:1px solid #ddd}table{border-collapse:collapse;width:100%}tr:first-child{font-weight:bold}h2{margin-top:32px}</style><main>'+''.join(parts)+'</main></html>')
 assert all(sha(p)==h for p,h in before.items());save(O/'manifest.json',{'script_sha256':sha(Path(__file__)),'files_sha256':{p.name:sha(p) for p in O.iterdir()},'prior_files_unchanged':len(before)})
 print(json.dumps(summary));print('Merged groups',json.dumps([g for g in components if len(g['members'])>1]));print('Conditional by latest batch',collections.Counter(r['latest_review_batch'] for r in shortlist))
if __name__=='__main__':main()
