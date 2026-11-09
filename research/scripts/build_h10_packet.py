"""Build an unscored review packet from the already frozen H10 selection.
No fitting, predictions, labels or network access. Preserve earlier artifacts.
"""
import collections, hashlib, html, json
from pathlib import Path
from prepare_development_expansion import keys
R=Path(__file__).resolve().parents[1]
O=R/'outputs/h10_review_2026-11-09'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,obj):
    p=O/name
    if p.exists(): raise ValueError('Refusing overwrite: '+str(p))
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
# Analyst paraphrases of primary pages retrieved November 9, 2026.
# Tuple: ID, URLs, customer, product, workflow, market, identity/evidence note, aliases.
E=[
(2,['https://www.smirta.com/smirta-innovations-seamlessly-transitions-comprehensive-oncology-practice-to-their-oncosmarto-platform'], 'Cancer-care practices and oncology operations teams.','AI-assisted oncology scheduling and resource-management platform.','Coordinates infusion scheduling, nurse assignments, physician appointments and lab resources.','Cancer-care delivery operations.','Official release names Smirta Innovations Inc. and describes an Oklahoma oncology practice deployment.',['Smirta']),
(5,['https://www.linkedin.com/showcase/westfield-fluid-controls-inc/'], '', 'Aviation and aerospace component manufacturing facility.','Manufactures as an affiliate of a hydraulics company.','Aviation and aerospace components.','Exact company-name LinkedIn page identifies Lafayette, Louisiana and affiliation with Westfield Hydraulics. Specific customer and product detail is limited.',['Westfield Hydraulics']),
(7,['https://investors.roc.ai/pr/roc-secures-643-million-us-department-of-justice-contract-for-digital-evidence-technology'], 'Government agencies and integrator partners.','Vision AI, biometrics, video analytics and digital-evidence software.','Ingests, reviews, analyzes and produces digital evidence, including mobile-phone and social-media data, for federal prosecutions.','Public safety, defense and digital commerce.','Official investor release names Rank One Computing Corporation d/b/a ROC. The archived event is a contract, not a financing round.',['Rank One Computing','Rank One Computing Corporation']),
(8,['https://ambitious.bio/about'], 'Teams training biological AI models.','Whole-body biological dataset with tissue-level molecular profiles.','Generates matched molecular measurements across organs and links them to donor clinical history for model development.','Biological AI and life-sciences data infrastructure.','Official about page matches the biological-data company in the archived announcement.',[]),
(9,['https://getmika.de/en','https://getmika.de/en/press'], 'German small businesses, startups and agencies.','AI-assisted bookkeeping and tax-preparation software.','Validates invoices, assigns accounts, prepares VAT returns and supports financial statements with accountant or tax-adviser involvement.','Small-business accounting in Germany.','Company press page links the same September 2026 funding announcement; English-language product page reviewed.',[]),
(10,['https://www.outerlimit.com/','https://www.outerlimit.com/company-news/outerlimit-launch'], 'Enterprises deploying AI agents.','Security and authorization layer for agentic AI.','Provides controls and observability over agent actions and enforces authorization policies.','Enterprise AI security.','Official launch announcement matches the archived pre-seed story.',[]),
(13,['https://thebloombrands.com/2021/05/04/capna-intellectual-dba-bloom-brands-launches-a-new-brand-treat-to-bring-back-old-school-cannabis-pre-rolls/','https://thebloombrands.com/about-us/'], 'Cannabis consumers.','Cannabis vape products and pre-roll brand.','Develops cannabis formulations and consumer vaping products.','Cannabis products.','Company-owned historical release explicitly identifies Capna Intellectual as d/b/a Bloom Brands; current about page supplies product context.',['Bloom Brands','Bloom']),
(18,['https://www.dextr.ai/'], 'Hotels, resorts and hospitality property managers.','AI workforce and guest-service automation.','Handles reservation conversations, guest requests, check-in and service coordination with hotel systems.','Hospitality operations.','Official homepage identifies hospitality products and the same $6.7M announcement.',[]),
(19,['https://trebellar.com/'], 'Corporate real-estate teams.','AI agents and unified real-estate data platform.','Analyzes portfolios, models space demand, extracts lease information and tracks renewals and expirations.','Corporate real-estate planning and operations.','Company product matches archived real-estate AI announcement.',[]),
(22,['https://supabase.com/'], 'Application developers.','Postgres development platform with database, authentication, storage and server-side functions.','Provides application backends, user management, data storage and real-time event synchronization.','Software infrastructure.','Official domain and product match Supabase. Early-stage eligibility has not been verified.',[]),
(23,['https://bilt.me/','https://bilt.me/terms'], 'People and teams building mobile applications.','AI mobile application builder.','Generates applications from descriptions or reference materials, supports phone previews and publication to app stores.','Mobile software development.','Domain matches the archived Bilt.me name; terms identify BuildingPP OU. Not Bilt Rewards.',['Bilt','BuildingPP']),
(24,['https://www.standardx.tech/','https://www.standardx.tech/news-stories/standardx-launches-with-ps10m-seed-round-to-create-the-rare-isotopes-needed-to-advance-medical-and-fusion-innovation'], 'Medical researchers, hospitals, drug developers and industrial users.','Particle-accelerator-based isotope production platform under development.','Plans scalable production of isotopes for cancer diagnosis and therapy, industrial applications and fusion fuel.','Medical materials, industry and energy.','Official launch announcement matches the archived isotope-refinery story. Planned production is not treated as a completed deployment.',[]),
(25,['https://www.rig.security/'], 'Enterprise security teams.','Identity-protection platform for human users, service accounts and AI agents.','Maps accounts, tokens and agents to their human owners to monitor and enforce access.','Cybersecurity and enterprise identity management.','Official homepage matches name, product and $12M seed announcement.',[]),
(27,['https://foundational.space/','https://foundational.space/news/foundational-emerges-from-stealth'], 'Satellite operators and space-mission teams.','Satellite laser-ranging network, retroreflectors and orbital-data platform.','Runs ground stations, measures satellite position and delivers ranging data for mission operations.','Space infrastructure and satellite tracking.','Official October 1 launch matches the archived £8.2M story. Not a similarly named enterprise-data company.',['Foundational Limited']),
(28,['https://www.efficient.computer/'], 'Developers of embedded and edge-computing applications.','Energy-efficient general-purpose processor architecture and compiler.','Compiles application code onto a distributed hardware architecture to run complete workloads with lower energy use.','Semiconductors and computing infrastructure.','Official company domain matches the archived processor-company story.',[]),
(29,['https://klang.ai/','https://trust.klang.ai/faq','https://klang.ai/newsroom/'], 'Businesses and institutions handling recorded conversations.','AI transcription, summarization and conversation-analysis software.','Makes conversations searchable and produces summaries and insights; offers EU hosting and customized on-premise configurations.','Enterprise conversation software.','Official newsroom links the exact Dealroom headline. Not Klang Games.',['Klang AI AB','Klang AI']),
(30,['https://www.mal.ai/','https://www.linkedin.com/company/maldigital/'], 'Individuals and businesses.','AI-enabled digital financial platform with personal and business offerings.','Describes money transfers, spending assistance and a business dashboard for payments, payroll and cash flow.','Digital financial services.','Company site and LinkedIn identify Mal. Some features are waitlisted or planned. A secondary financing source dates the $230M event to January, so archived October recency and Seed classification remain unverified.',[])
]
def build():
    selection=json.loads((O/'selection.json').read_text()); protocol=json.loads((O/'protocol.json').read_text())
    protected={tuple(k) for k in protocol['protected_keys']}; byid={n:v for n,*v in E}
    records=[]; overlaps=[]; seen=set()
    for a in selection['records']:
        n=int(a['review_id'].split('-')[1]); v=byid.get(n)
        if v:
            urls,c,p,w,m,note,aliases=v
            fields=dict(Customer=c,Product=p,Workflow=w,Market=m)
            text=' '.join(k+': '+value for k,value in fields.items() if value)
        else:
            urls=[]; aliases=[]; fields=dict(Customer='',Product='',Workflow='',Market=''); text=''
            note='No sufficiently specific official website or LinkedIn product description was verified in bounded identity research. Filing or headline alone does not establish a business capability.'
            if n==4: note+=' Candidate domain togglebio.com could not be retrieved.'
            if n==26: note='The archived company field contains a promotional crypto headline. A matching token-brand website was located, but legal company identity was not established; leave product input empty.'
        row={**a,'aliases':sorted(set(a['aliases']+aliases)), 'evidence_fields':fields,'evidence_description':text,
             'description_url':urls[0] if urls else None,'additional_source_urls':urls[1:], 'description_sourced':bool(text),
             'features':{'product_description':text},'evidence_note':note,'evidence_checked_on':'2026-11-09',
             'public_fit':None,'strategic_priority':None,'reviewer_note':'','training_eligible':False,
             'funding_note':'Original collector record is unverified. Stage and current open-raise status are not established. SEC amounts sold are not confirmed round sizes.'}
        if n==7: row['funding_note']='Verified contract announcement, not a venture financing round. The $64.3M figure is a multi-year contract ceiling including options.'
        if n==26: row['funding_note']='Promotional token-presale headline; not verified as a venture-company financing.'
        if n==30: row['funding_note']='Archived October event may repeat January financing. Recency and Seed stage are not verified.'
        kk=keys(row); hits=kk&protected
        if row['stable_company_id'] in protocol['prior_ids']:hits.add(('stable_company_id',row['stable_company_id']))
        row['evaluation_eligible']=not bool(hits)
        if hits:overlaps.append({'review_id':row['review_id'],'company':row['company'],'hits':sorted(hits)})
        duplicates=kk&seen
        if duplicates:raise ValueError('Within-packet overlap '+str(duplicates))
        seen.update(kk); records.append(row)
    packet=dict(version='h10-unseen-review-v1',created_on='2026-11-09',labels_frozen=False,
      purpose='Independent unseen-company archive evaluation. No predictions until labels frozen.',
      model_input_allowlist=['evidence_description'],description_date_note='November descriptions applied to an October archive, not a prospective temporal test.',
      records=records)
    save('review-packet.json',packet)
    digest=sha(O/'review-packet.json')
    labelrows=[dict(review_id=r['review_id'],company=r['company'],public_fit=None,strategic_priority=None,reviewer_note='') for r in records if r['evaluation_eligible']]
    template=dict(version='h10-labels-v1',packet_sha256=digest,labels_frozen=False,records=labelrows)
    save('labels-template.json',template)
    save('enrichment.json',dict(checked_on='2026-11-09',method='Bounded web identity lookup, primary company pages or LinkedIn fallback. Analyst paraphrases; vendor claims are not independently validated performance.',records=[{k:r[k] for k in ['review_id','company','aliases','evidence_fields','evidence_description','description_url','additional_source_urls','description_sourced','evidence_note','funding_note']} for r in records]))
    save('validation.json',dict(records=len(records),source_counts=dict(collections.Counter(r['source_group'] for r in records)),description_coverage=dict(collections.Counter(r['source_group'] for r in records if r['description_sourced'])),sourced=sum(r['description_sourced'] for r in records),unsourced=sum(not r['description_sourced'] for r in records),overlap_exclusions=overlaps,within_packet_overlap_count=0,labels_filled=0,test_predictions_generated=False,input_sha256={p:sha(O/p) for p in ['protocol.json','selection.json','model.json','keyword-baseline.json']}))
    render(records,template)
    (O/'README.md').write_text('''# H10 — independent company review

Open review.html in a browser. Select High, Medium, Low or Unknown for every company. Add a short team/task explanation for High or Medium. Download the answers JSON and upload it in the project conversation. No terminal or model download is needed. You can also answer in chat by H10 identifier. Download a draft before closing; browser storage is only a convenience. Imported answers must match the packet hash and full identifier list.

This is a source-balanced random archive sample, not a shortlist of recommended investments: 15 SEC-containing records and 15 news records selected deterministically from the October 9 archive. Bounded enrichment found 17 company/LinkedIn descriptions and left 13 unsourced. Unknown is appropriate when evidence is insufficient; it is not Low. Retain missing cases to report coverage. Automated identity checks supplement research but cannot exclude undiscovered corporate relationships. See validation.json for any overlap exclusions; do not replace them.

The candidate is a fixed TF-IDF multinomial logistic classifier trained on all 48 development examples with their refreshed evidence descriptions. model.json and keyword-baseline.json were saved before this review. No H10 predictions have been generated. Human answers must be validated and frozen before scoring. Keep the first result; never tune on these labels. Review targets organizational applicability, not funding stage or strategic buying priority. Optional strategic ratings remain separate.

Descriptions are November 9 paraphrases of company claims. This is not an as-of-October reconstruction or prospective temporal test. Missing descriptions cause model abstention. ROC is a contract, AlphaPepe is a promotional token headline, and Mal has a funding-recency concern. Archived source URLs and raw events are preserved; no SEC amount is promoted to a confirmed venture round. No current open raise is confirmed. This work does not refresh the live collector or change the website.

After labels are frozen: report macro precision/recall/F1 and confusion matrix, binary relevance, ranking P/R/NDCG at valid cutoffs, keyword and always-review comparisons, source-stratified coverage, and abstentions. Do not report @20 when fewer than 20 scorable judged companies exist. Small sample and one reviewer limit conclusions. No claim of population representativeness or model superiority is justified before evaluation. The original proposal's larger sample targets remain outstanding.
''')
    save('manifest.json',dict(script_sha256=sha(Path(__file__)),files_sha256={p.name:sha(p) for p in sorted(O.iterdir()) if p.is_file()}))
    print(json.dumps(json.loads((O/'validation.json').read_text()),indent=2))
def render(records,template):
    esc=html.escape; cards=[]
    for r in records:
        if not r['evaluation_eligible']:continue
        rid=r['review_id']; description=''.join('<p><b>'+esc(k)+':</b> '+esc(v)+'</p>' for k,v in r['evidence_fields'].items() if v)
        if not description:description='<p class="missing">Insufficient verified product information. Use Unknown if the evidence does not support a judgment; you do not need to guess.</p>'
        urls=([r['description_url']]+r['additional_source_urls']) if r['description_url'] else []
        links=' '.join('<a target="_blank" rel="noopener noreferrer" href="'+esc(u,quote=True)+'">Company source '+str(i+1)+'</a>' for i,u in enumerate(urls))
        original=''.join('<li><a target="_blank" rel="noopener noreferrer" href="'+esc(u,quote=True)+'">Archived source '+str(i+1)+'</a></li>' for i,u in enumerate(r['source_urls']))
        opts='<option value="">Choose a rating</option>'+''.join('<option>'+v+'</option>' for v in ['High','Medium','Low','Unknown'])
        cards.append('<article id="'+rid+'"><small>'+rid+' · '+esc(r['source_group'])+'</small><h2>'+esc(r['company'])+'</h2>'+description+'<p>'+links+'</p><p class="note">'+esc(r['evidence_note'])+'</p><details><summary>Source and funding context</summary><p>'+esc(r['funding_note'])+'</p><ul>'+original+'</ul></details><label for="'+rid+'-fit">Organizational applicability</label><select id="'+rid+'-fit" data-id="'+rid+'" data-field="public_fit">'+opts+'</select><label for="'+rid+'-note">Reason / team and task</label><textarea id="'+rid+'-note" data-id="'+rid+'" data-field="reviewer_note" rows="2" placeholder="Brief explanation; avoid confidential information"></textarea><details><summary>Optional strategic interest</summary><label for="'+rid+'-priority">Your organization’s buying interest</label><select id="'+rid+'-priority" data-id="'+rid+'" data-field="strategic_priority">'+opts+'</select></details></article>')
    script='const TEMPLATE='+json.dumps(template).replace('<','\\u003c')+';\n'+JS
    page='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>H10 company review · Venture Sourcing Lab</title><style>
*{box-sizing:border-box}body{margin:0;background:#f3f6f7;color:#163442;font:16px/1.55 system-ui,sans-serif}main{max-width:880px;margin:36px auto;padding:0 20px 50px}h1{font-size:clamp(28px,5vw,42px);line-height:1.1;letter-spacing:-1px}h2{font-size:24px;margin:6px 0 20px}article,.guide{background:white;border:1px solid #d6e0e4;border-radius:16px;padding:26px;margin:22px 0}small,.note{color:#526b76}.note{font-size:14px}.missing{background:#fff7e7;padding:14px;border-radius:8px}a{color:#006881;margin-right:14px}label{display:block;font-weight:600;margin-top:18px}select,textarea{font:inherit;width:100%;padding:11px;margin-top:7px;border:1px solid #adc2ca;border-radius:8px;background:white;color:#163442}summary{cursor:pointer;margin:12px 0}button,.file{font:inherit;border:0;border-radius:8px;background:#174956;color:white;padding:12px 16px;cursor:pointer}.toolbar{position:sticky;bottom:0;background:#e1eeee;border:1px solid #b4cfd1;padding:15px;display:flex;flex-wrap:wrap;gap:12px;align-items:center;border-radius:12px}.toolbar label{margin:0}#progress{margin-right:auto}#status{font-size:14px}li{margin:8px 0}button:focus-visible,a:focus-visible,summary:focus-visible{outline:3px solid #be7900;outline-offset:4px}@media print{.toolbar{position:static}article{break-inside:avoid}}
</style><main><small>VENTURE SOURCING LAB · INDEPENDENT REVIEW H10</small><h1>Does the capability fit?</h1><p>30 unseen archive records. Rate the company’s supported use case for insurance operations and employee benefits. No model scores or suggested ratings are shown.</p><section class="guide"><b>Use the same four ratings</b><ul><li><b>High:</b> strong supported fit to life/health insurance, employee benefits or their operations.</li><li><b>Medium:</b> a specific plausible transferable corporate workflow that needs more diligence.</li><li><b>Low:</b> no supported organizational use case.</li><li><b>Unknown:</b> insufficient evidence or uncertain identity.</li></ul><p>For High or Medium, name the team and task. Generic “AI” or “healthcare” wording is not enough. Keep funding, buying interest and existing internal tools separate from capability fit.</p><p>This is an October archive sample, not a recommended deal list or newly collected November funding. Company descriptions were checked November 9. Some records have insufficient information; Unknown is a useful answer.</p><p>Review all 30, then download and upload your answers in our conversation. You can save a draft and resume later. No Terminal is needed.</p></section>'''+''.join(cards)+'''<div class="toolbar"><strong id="progress" aria-live="polite"></strong><button id="download">Download my answers</button><label class="file" for="restore">Restore saved answers</label><input type="file" id="restore" accept=".json,application/json" hidden></div><p id="status" role="status">Download your answers before closing; browser draft saving is best effort.</p></main><script>'''+script+'</script></html>'
    (O/'review.html').write_text(page)
    Path('/tmp/h10-form.js').write_text(script)
JS=r'''
let answers=structuredClone(TEMPLATE); const KEY='venture-h10-'+TEMPLATE.packet_sha256;
const choices=['High','Medium','Low','Unknown'];
function validate(x){
 if(!x||x.packet_sha256!==TEMPLATE.packet_sha256||!Array.isArray(x.records)||x.records.length!==TEMPLATE.records.length)throw Error('Wrong packet or incomplete identifier list.');
 const ids=new Set();
 for(const r of x.records){const t=TEMPLATE.records.find(t=>t.review_id===r.review_id);if(!t||ids.has(r.review_id)||r.company!==t.company)throw Error('Company identifiers do not match.');ids.add(r.review_id);for(const f of ['public_fit','strategic_priority'])if(r[f]!==null&&!choices.includes(r[f]))throw Error('Invalid rating.');if(typeof r.reviewer_note!=='string')throw Error('Invalid note.');}
 return {...structuredClone(TEMPLATE),records:TEMPLATE.records.map(t=>{const r=x.records.find(r=>r.review_id===t.review_id);return {...t,public_fit:r.public_fit,strategic_priority:r.strategic_priority,reviewer_note:r.reviewer_note};})};
}
function progress(){document.getElementById('progress').textContent=answers.records.filter(r=>r.public_fit!==null).length+' / '+answers.records.length+' rated';}
function display(){document.querySelectorAll('[data-field]').forEach(el=>{el.value=answers.records.find(r=>r.review_id===el.dataset.id)[el.dataset.field]||'';});progress();}
function persist(){try{localStorage.setItem(KEY,JSON.stringify(answers));document.getElementById('status').textContent='Draft saved in this browser. Download a copy before closing.';}catch{document.getElementById('status').textContent='Browser saving unavailable. Download a copy to preserve your answers.';}}
try{const old=localStorage.getItem(KEY);if(old)answers=validate(JSON.parse(old));}catch{document.getElementById('status').textContent='Could not restore a browser draft. You can import a downloaded answers file.';}
document.querySelectorAll('[data-field]').forEach(el=>el.addEventListener('input',()=>{const row=answers.records.find(r=>r.review_id===el.dataset.id);row[el.dataset.field]=el.dataset.field==='reviewer_note'?el.value:(el.value||null);progress();persist();}));
document.getElementById('download').addEventListener('click',()=>{const out={...answers,exported_at:new Date().toISOString(),complete:answers.records.every(r=>r.public_fit!==null)};const url=URL.createObjectURL(new Blob([JSON.stringify(out,null,2)+'\n'],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='h10-review-answers.json';document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);document.getElementById('status').textContent=out.complete?'Answers downloaded. Upload h10-review-answers.json in our conversation.':'Draft downloaded. Finish the remaining ratings before submitting.';});
document.getElementById('restore').addEventListener('change',async ev=>{try{const file=ev.target.files[0];if(!file)return;const incoming=validate(JSON.parse(await file.text()));if(answers.records.some(r=>r.public_fit!==null||r.reviewer_note)&&!confirm('Replace the current draft with this saved answers file?'))return;answers=incoming;display();persist();}catch(e){document.getElementById('status').textContent='Import rejected: '+e.message;}finally{ev.target.value='';}});
display();
'''
if __name__=='__main__':build()
