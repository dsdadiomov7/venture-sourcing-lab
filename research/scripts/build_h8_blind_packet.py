"""Build the fixed H8 review from saved primary-source enrichment. No model scoring."""
import json,hashlib,html
from pathlib import Path
from urllib.parse import urlsplit
from prepare_development_expansion import keys
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/h8_blind_review_2026-10-14'
def read(p):return json.loads(p.read_text())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2,ensure_ascii=False)+'\n')
def main():
 if (OUT/'review-packet.json').exists():raise SystemExit('Review packet already exists; do not overwrite a frozen study.')
 protocol=read(OUT/'protocol.json');sel=read(OUT/'selection.json');enrich=read(OUT/'enrichment.json')
 for p,h in {**protocol['frozen_artifacts_sha256'],**protocol['protected_input_sha256']}.items():assert sha(ROOT/p)==h,p
 reg=read(ROOT/'outputs/final_test_boundary_2026-10-06/registry.json')
 protected={tuple(k) for r in reg['records'] for k in r['identity_keys']}
 for p in protocol['protected_input_sha256']:
  if p.endswith('review-packet.json') or p.endswith('development-packet.json'):
   for row in read(ROOT/p)['records']:protected.update(keys(row))
 by={r['review_id']:r for r in enrich['records']};assert len(by)==30
 rows=[];exclusions=[];seen=set()
 for a in sel['records']:
  e=by[a['review_id']];description=e['description'];sourced=e['description_status']=='sourced'
  assert (bool(description) and bool(e['description_url']))==sourced
  if sourced:assert len(description.split())<=80 and urlsplit(e['description_url']).scheme=='https'
  r={'review_id':a['review_id'],'company':a['company'],'stable_company_id':a['stable_company_id'],'aliases':sorted(set(a['aliases']+e.get('aliases',[]))),
      'source_group':a['source_group'],'source_urls':a['source_urls'],'archived_events':a['records'],
      'features':{'product_description':description},'text':description,'description_sourced':sourced,**e,
      'applicability':None,'strategic_priority':None,'reviewer_note':None,'eligible_for_test':True,
      'funding_status':'Not adjudicated; archived events are source assertions, not confirmed early-stage funding or current open raises.'}
  hits=keys(r)&protected
  if hits:r['eligible_for_test']=False;exclusions.append({'review_id':r['review_id'],'reason':'Newly discovered prior identity overlap','keys':sorted(hits)})
  if keys(r)&seen:raise ValueError('Duplicate test company identity')
  seen.update(keys(r));rows.append(r)
 assert len(rows)==30 and sum(r['source_group']=='SEC-containing' for r in rows)==15
 packet={'version':protocol['version'],'purpose':'blind_test_not_training','created_on':'2026-10-14','selection_frozen_commit':enrich['selection_frozen_commit'],
 'protocol_sha256':sha(OUT/'protocol.json'),'selection_sha256':sha(OUT/'selection.json'),'enrichment_sha256':sha(OUT/'enrichment.json'),
 'labels_frozen':False,'prediction_status':'Not run. Human labels must be frozen first.',
 'scope_version':'unum-applicability-d7-0.5','sampling_note':protocol['frame'],
 'rubric':{'High':'Strong supported fit to life/health insurance, employee benefits or their operations.','Medium':'Plausible, specific transferable corporate workflow, including claims, recruiting, technology or financial/M&A operations; further diligence needed.','Low':'No supported organizational use case; commercial insurance, hospitals, lending or generic AI alone are not sufficient.','Unknown':'Insufficient evidence or uncertain company identity; do not guess from the name or financing headline.'},
 'label_guidance':'Use the evidenced business and workflow. Keep existing internal tools, prior relationships and willingness to buy in the separate optional strategic-interest field. Proposed uses are reviewer hypotheses, not product facts.',
 'records':rows}
 save(OUT/'review-packet.json',packet)
 ph=sha(OUT/'review-packet.json')
 save(OUT/'labels-template.json',{'version':protocol['version'],'packet_sha256':ph,'purpose':'blind_test_not_training','labels_frozen':False,'records':[{'review_id':r['review_id'],'company':r['company'],'applicability':None,'strategic_priority':None,'reviewer_note':None} for r in rows]})
 validation={'selected':30,'sourced_descriptions':sum(r['description_sourced'] for r in rows),'unverified_descriptions':sum(not r['description_sourced'] for r in rows),'source_counts':{lane:sum(r['source_group']==lane for r in rows) for lane in ['SEC-containing','news-only']},'sourced_by_source':{lane:sum(r['source_group']==lane and r['description_sourced'] for r in rows) for lane in ['SEC-containing','news-only']},'identity_overlap_exclusions':exclusions,'substitutions':0,'labels_filled':0,'predictions_run':False,'frozen_and_protected_input_hashes_verified':True,'selection_limit':'October 9 reconciled archive; not live October 14 flow or a prospective temporal sample.'}
 save(OUT/'validation.json',validation)
 render(rows,ph,packet)
 (OUT/'README.md').write_text('''# H8 blind review — 30 unseen archive records

The current D7 model, applicability definition, thresholds and original/updated keywords were frozen by hash before selecting this packet. Protocol and sample were committed at 5747b674eccbf42110186165ff320a0ea0d8c906 before description enrichment or reviewer labels. No predictions have been generated.

Sample: 15 SEC-containing and 15 news-only company records, selected using a fixed salted SHA256 ordering after prior-identity exclusions. Eligible archive strata contain 359 SEC-containing and 132 news-only records. The source is the reconciled October 9 snapshot, not new October 14 funding. This is an unseen-company evaluation within an existing archive, not a temporal backtest or live population sample. The earlier archive reconciliation already involved exclusions; conclusions apply only to that frame.

22 descriptions were sourced from company websites or company LinkedIn pages: 8 SEC-containing and 14 news-only. Eight retain empty descriptions because a primary company description or exact identity could not be verified. Missing descriptions were not replaced with easier companies or generic SEC industry text. Pictura Bio's possible parent/site relationship is recorded as a gap, not assumed to establish the exact US issuer. No source-based relevance labels are assigned. No prior identities overlap after enrichment; no replacements were made.

Open review.html, review ten cards at a time and download h8-review-answers.json. Replying in the conversation is also acceptable. Fields start blank. Choose Unknown when the evidence is insufficient; a missing description is not automatically Low. Capability/applicability and strategic interest remain separate. The form contains no model scores. Download answers before closing; the form does not automatically persist input. An optional import button can restore a previous H8 export with matching packet hash and identities.

Rate applicability independently of funding. Some raw records may represent public companies, investment vehicles, contracts or later-stage events. They remain present to expose collector quality; a search hit does not confirm a recent Series B-or-earlier financing. SEC amounts sold remain issuer-reported securities amounts, not round sizes. No current open raises are established here.

After labels are frozen, evaluate the already saved model without fitting, changing thresholds or revising rules. Unknown labels stay outside judged relevance denominators, with coverage reported. Missing descriptions cause abstention, not automatic negative predictions. Report source-specific and balanced-sample metrics, plus explicitly weighted archive estimates only where justified by sampling fractions. All 30 records remain in the coverage audit. Do not claim that a small, selected archive test proves live performance.

If alias enrichment later reveals prior exposure, flag and exclude that company without replacement. Do not move difficult or low-rated cases into development to improve the test result. H8 stays excluded from future training for this comparison. A single reviewer is used as requested.

Reproduction: select_h8_blind_review.py recreates protocol/selection in a clean output directory; enrichment.json is analyst-authored primary-source evidence; build_h8_blind_packet.py verifies frozen artifacts and generates the blind packet and form. Both scripts refuse output overwrite. Earlier D7 and F1/U5 files remain unchanged.
''')
 save(OUT/'manifest.json',{'files_sha256':{p.name:sha(p) for p in sorted(OUT.iterdir()) if p.name!='manifest.json'},'builder_sha256':sha(Path(__file__))})
 print(json.dumps(validation))

def render(rows,ph,packet):
 esc=html.escape;cards=[]
 for i,r in enumerate(rows):
  links=[]
  if r['description_url']:links.append(('Company description',r['description_url']))
  links += [('Supporting source',u) for u in r['additional_source_urls']]
  links += [('Original SEC filing' if r['source_group']=='SEC-containing' else 'Original news record',r['source_urls'][0])]
  desc=esc(r['description']) if r['description_sourced'] else '<b>Company description not verified.</b> '+esc(r['description_gap'])
  opts='<option value="">Choose…</option>'+''.join(f'<option>{v}</option>' for v in ['High','Medium','Low','Unknown'])
  cards.append(f'''<article data-batch="{i//10+1}"><div class="meta">{r['review_id']} · {esc(r['source_group'])}</div><h2>{esc(r['company'])}</h2><p>{desc}</p><p class="links">'''+ ' · '.join(f'<a href="{esc(u,quote=True)}" target="_blank" rel="noopener noreferrer">{esc(n)}</a>' for n,u in links)+f'''</p><details><summary>Source and identity notes</summary><p>{esc(r['identity_note'] or r['description_gap'])}</p><p>{esc(r['funding_status'])}</p></details><div class="fields"><label>Applicability to Unum<select data-field="applicability">{opts}</select></label><label>Strategic interest (optional)<select data-field="strategic_priority">{opts}</select></label></div><label>Short reason or possible workflow<textarea data-field="reviewer_note" rows="2"></textarea></label></article>''')
 payload=json.dumps([{'review_id':r['review_id'],'company':r['company']} for r in rows]).replace('<','\\u003c')
 doc='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Venture Sourcing Lab — Blind Review H8</title><style>
*{box-sizing:border-box}body{margin:0;background:#eff3f2;color:#17332d;font:16px/1.6 system-ui,sans-serif}main{max-width:900px;margin:auto;padding:38px 22px 80px}.meta{font-size:12px;letter-spacing:1px;text-transform:uppercase;color:#52766c;font-weight:700}h1{font-size:clamp(30px,5vw,44px);letter-spacing:-1.2px;line-height:1.15}h2{font-size:23px;margin:8px 0}.guide{padding:20px;background:#dfece6;border-radius:14px}article{padding:24px;background:white;border:1px solid #d5e1db;border-radius:17px;margin:20px 0}nav{display:flex;gap:9px;flex-wrap:wrap;margin:23px 0}button{font:inherit;border:1px solid #aebfb6;background:white;color:#1b4c3f;border-radius:9px;padding:10px 16px;cursor:pointer}button[aria-pressed=true],.primary{background:#205843;color:white}a{color:#26735a}.links,details{font-size:14px}summary{cursor:pointer}.fields{display:grid;grid-template-columns:1fr 1fr;gap:18px;margin-top:20px}label{display:block;font-size:14px;font-weight:600}select,textarea{display:block;width:100%;font:inherit;padding:11px;border:1px solid #bacdc2;border-radius:8px;margin:7px 0 15px;background:white;color:#19382d}.footer{background:#e0eae4;border:1px solid #bccfc2;border-radius:13px;padding:17px;display:flex;gap:12px;flex-wrap:wrap;align-items:center;justify-content:space-between}small{font-size:13px}.import{margin:20px 0}#status{font-size:14px} @media(max-width:560px){.fields{grid-template-columns:1fr;gap:0}article{padding:18px}}@media print{nav,.footer,.import,select,textarea{display:none}article{display:block!important;break-inside:avoid}main{padding:0}}
</style></head><body><main><header><div class="meta">Venture Sourcing Lab · H8 · Blind review</div><h1>How relevant are these companies?</h1><p>30 unseen records from the stored SEC and news collection. Review ten at a time. No predictions or suggested ratings are shown.</p></header><div class="guide"><p><b>High:</b> strong supported fit for life/health insurance, employee benefits or their operations.<br><b>Medium:</b> a specific plausible corporate workflow, including recruiting, technology or financial/M&amp;A work, needing more diligence.<br><b>Low:</b> no supported organizational use case.<br><b>Unknown:</b> not enough information or unclear company identity.</p><p>Commercial insurance, hospital care, lending or generic AI alone are not enough. Rate the business capability, independently of financing. Put existing-tool concerns or purchasing interest in the separate optional field.</p><p><b>Eight descriptions remain unverified.</b> Do not guess from a name or funding headline. Unknown is a valid answer.</p><small>Sample drawn from the October 9 archive, not newly collected funding. Company descriptions were checked October 14. Company claims are not independent product validation.</small></div><nav aria-label="Review batches"><button data-page="1" aria-pressed="true">Batch 1 · 1–10</button><button data-page="2" aria-pressed="false">Batch 2 · 11–20</button><button data-page="3" aria-pressed="false">Batch 3 · 21–30</button></nav>'''+''.join(cards)+'''<div class="footer"><span id="progress" aria-live="polite">0 / 30 ratings entered</span><button class="primary" id="download">Download my answers</button></div><p><small>Download before closing; entries are not saved automatically. You can upload your answers here in our conversation, or reply with company, rating and reason.</small></p><div class="import"><label>Restore a previous H8 answers file (optional)<input type="file" id="restore" accept="application/json,.json"></label><p id="status" aria-live="polite"></p></div></main><script>
const VERSION='h8-blind-applicability-v1',HASH='PACKETHASH',records=PAYLOAD;
const articles=[...document.querySelectorAll('article')];
function show(n){articles.forEach(a=>a.hidden=a.dataset.batch!==String(n));document.querySelectorAll('[data-page]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.page===String(n))));}
document.querySelectorAll('[data-page]').forEach(b=>b.addEventListener('click',()=>show(b.dataset.page)));show(1);
function answers(){return records.map((r,i)=>({...r,...Object.fromEntries([...articles[i].querySelectorAll('[data-field]')].map(el=>[el.dataset.field,el.value||null]))}));}
function progress(){document.getElementById('progress').textContent=answers().filter(r=>r.applicability).length+' / 30 ratings entered';}
document.addEventListener('change',progress);
document.getElementById('download').addEventListener('click',()=>{const v={version:VERSION,packet_sha256:HASH,purpose:'blind_test_not_training',labels_frozen:false,records:answers()};const url=URL.createObjectURL(new Blob([JSON.stringify(v,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='h8-review-answers.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
document.getElementById('restore').addEventListener('change',async e=>{const status=document.getElementById('status');try{const file=e.target.files[0];if(!file)return;const v=JSON.parse(await file.text());if(v.version!==VERSION||v.packet_sha256!==HASH||!Array.isArray(v.records)||v.records.length!==records.length)throw Error('File does not match this H8 packet.');const by=new Map(v.records.map(r=>[r.review_id,r]));if(by.size!==records.length)throw Error('Duplicate or missing IDs.');for(const r of records){const x=by.get(r.review_id);if(!x||x.company!==r.company)throw Error('Company identity mismatch.');for(const k of ['applicability','strategic_priority'])if(![null,'','High','Medium','Low','Unknown'].includes(x[k]))throw Error('Invalid rating.');if(x.reviewer_note!==null&&typeof x.reviewer_note!=='string')throw Error('Invalid note.');}for(let i=0;i<records.length;i++){const x=by.get(records[i].review_id);for(const el of articles[i].querySelectorAll('[data-field]')){const incoming=x[el.dataset.field];if(incoming&&el.value&&incoming!==el.value)throw Error('Conflicting answers. Download current answers before restoring another file.');}}for(let i=0;i<records.length;i++){const x=by.get(records[i].review_id);for(const el of articles[i].querySelectorAll('[data-field]'))if(x[el.dataset.field])el.value=x[el.dataset.field];}progress();status.textContent='Answers restored. Blank imported fields did not erase current entries.';}catch(error){status.textContent=error.message;}});
</script></body></html>'''.replace('PACKETHASH',ph).replace('PAYLOAD',payload)
 (OUT/'review.html').write_text(doc)
if __name__=='__main__':main()
