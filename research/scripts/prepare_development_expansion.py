"""Build D7 development review; offline, no training or live collector changes.
Run: python research/scripts/prepare_development_expansion.py
Refuses to overwrite existing outputs. Reuses the study's identity-key policy.
"""
import collections
import hashlib
import html
import json
from pathlib import Path
from urllib.parse import urlsplit
from compare_development import identity_keys, legal_name
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/development_expansion_2026-10-14'
SOURCES=[
 'data/enrichment/development_expansion_2026-10-14.json',
 'outputs/final_review_2026-10-09/selection.json',
 'outputs/final_test_boundary_2026-10-06/registry.json',
 'outputs/final_review_2026-10-09/review-packet.json',
 'outputs/unum_fresh_review_2026-10-13/review-packet.json',
 'outputs/screening_development_2026-10-14/development-packet.json',
]
def read(p):return json.loads((ROOT/p).read_text())
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,obj):p.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def keys(row):
    result=set(identity_keys({**row,'source_urls':row.get('source_urls',[]),'features':row.get('features',{})}))
    result.update(('name',legal_name(a)) for a in row.get('aliases',[]))
    for u in row.get('additional_source_urls',[]):
        host=(urlsplit(u).hostname or '').removeprefix('www.')
        if host.endswith('linkedin.com'):
            parts=urlsplit(u).path.strip('/').split('/')
            if len(parts)>1 and parts[0]=='company':result.add(('linkedin_company',parts[1].lower()))
        elif host not in {'prnewswire.com','sec.gov','news.google.com','git.enquanta.com'}:
            result.add(('description_host',host))
    return result

def build():
    if OUT.exists():raise SystemExit('Output already exists; preserve it and use a new version for changes.')
    evidence,selection,registry,f1,u5,d6=[read(p) for p in SOURCES]
    archived={r['stable_company_id']:r for r in selection['reconciled_candidates']}
    protected=set(tuple(k) for r in registry['records'] for k in r['identity_keys'])
    prior_ids=set()
    for packet in [f1,u5,d6]:
        for r in packet['records']:
            protected.update(keys(r));prior_ids.add(r.get('stable_company_id') or r.get('company_id'))
    records=[];seen=set();overlaps=[]
    for e in evidence['records']:
        a=archived.get(e['archived_company_id']) if e['archived_company_id'] else None
        if e['archived_company_id'] and a is None:raise ValueError('Missing archive identity')
        row={**e,'stable_company_id':e['archived_company_id'] or 'discovery:'+hashlib.sha256(e['website'].encode()).hexdigest()[:16],
             'aliases':sorted(set(e.get('aliases',[])+(a['aliases'] if a else [])+[e['company']])),
             'source_group':a['source_group'] if a else 'targeted-discovery',
             'source_urls':a['source_urls'] if a else [],
             'description_url':e['website'],'description_sourced':True,
             'features':{'product_description':e['description']},
             'archived_events':a['records'] if a else [],
             'public_fit':None,'strategic_priority':None,'reviewer_note':None,
             'funding':{'stage':e.get('supported_stage','Unknown'),'stage_source_url':e.get('stage_source_url'),
                'announcement_date':e.get('announcement_date'),'announced_amount_millions':e.get('announced_amount_millions'),
                'currency':e.get('announced_currency'),'current_open_raise':None,
                'recent_90_day_early_stage_verified':True if e.get('announcement_date')=='2026-09-30' else None,
                'status':'company_announced_recent_seed' if e.get('announcement_date') else ('not_assessed_discovery' if not a else 'incomplete_funding_verification')}}
        row['text']=row['features']['product_description']
        row['text_sha256']=hashlib.sha256(row['text'].encode()).hexdigest()
        row['training_eligible']=False
        kk=keys(row);hits=kk&protected
        if row['stable_company_id'] in prior_ids:hits.add(('stable_company_id',row['stable_company_id']))
        if hits:overlaps.append({'company':row['company'],'keys':sorted(hits)})
        if seen&kk:raise ValueError('Duplicate expansion identity: '+row['company'])
        seen.update(kk)
        assert 8<=len(row['description'].split())<=80
        for url in [row['website']]+row['source_urls']+row['additional_source_urls']:
            assert urlsplit(url).scheme=='https' and urlsplit(url).hostname
        records.append(row)
    if overlaps:raise ValueError('Protected overlap: '+json.dumps(overlaps))
    assert len(records)==24 and len({r['review_id'] for r in records})==24
    assert collections.Counter(r['source_group'] for r in records)=={'SEC-containing':8,'news-only':8,'targeted-discovery':8}
    for r in records:
        assert all(r[k] is None for k in ['public_fit','strategic_priority','reviewer_note'])
        if r['source_group']=='targeted-discovery':assert r['archived_events']==[] and r['funding']['recent_90_day_early_stage_verified'] is None
        assert r['funding']['current_open_raise'] is None
    OUT.mkdir()
    packet={'version':'d7-development-expansion-v1','created_on':'2026-10-14',
        'purpose':'purposeful_development_only_not_holdout','labels_frozen':False,
        'selection':'24 manually selected examples: 8 SEC-containing, 8 news-only from the archived October 9 frame, and 8 targeted discovery examples. Not random, representative or a performance test.',
        'model_input_allowlist':['features.product_description'],
        'funding_caution':'Archived SEC amounts sold are issuer-reported securities amounts, not verified round sizes. Filing dates are not financing close dates. No current open raises are confirmed. News headlines remain assertions unless separately corroborated.',
        'label_contract':{'public_fit':'High/Medium/Low/Unknown based on evidenced capability for insurance back-office automation, related insurtech or AI employee benefits. Ignore funding, existing internal tools and current purchasing interest.',
            'strategic_priority':'Optional High/Medium/Low/Unknown for personal organizational interest. Never an input or target for the public-capability model.',
            'reviewer_count':1,'prior_d6_labels':'Preserved unchanged; mixed strategic/public semantics must be resolved before public-capability training.'},
        'records':records}
    save(OUT/'review-packet.json',packet)
    save(OUT/'labels-template.json',{'packet_sha256':digest(OUT/'review-packet.json'),'purpose':'development_only','labels_frozen':False,'records':[{'review_id':r['review_id'],'company':r['company'],'public_fit':None,'strategic_priority':None,'reviewer_note':''} for r in records]})
    save(OUT/'validation.json',{'records':24,'source_counts':dict(collections.Counter(r['source_group'] for r in records)),
        'protected_registry_records':len(registry['records']),'prior_test_records':len(f1['records'])+len(u5['records']),
        'prior_d6_records':len(d6['records']),'identity_overlap_count':0,'identity_policy':'Existing study identity keys plus aliases and additional official domains; cannot exclude undiscovered corporate relationships.',
        'candidate_issuer_matches':['D7-011','D7-014'],'source_descriptions':24,'labels_filled':0,'trained_models':0,'new_test_metrics':False,
        'input_sha256':{p:digest(ROOT/p) for p in SOURCES}})
    render(records)
    (OUT/'README.md').write_text('''# Development expansion D7 — 2026-10-14

24 additional examples: eight SEC-containing, eight archived news, eight targeted discovery. With D6, this creates 32 examples for the new development collection; only D6 has submitted ratings. No model has been retrained.

Open review.html and start with batch 1 (eight companies). Answer here in the conversation or use the optional form and download its JSON. No Python, model download or terminal is needed for labeling.

Rate public capability fit separately from organizational interest. High means direct supported insurance/benefits use; Medium means an evidenced adjacent capability with a concrete plausible workflow; Low means no supported fit; Unknown means insufficient evidence. Do not lower capability fit just because an internal solution exists. Strategic priority is optional and kept separate. Reviewer labels are blank and no model recommendations are shown.

Selection is purposeful and source-enriched. The targeted-discovery lane is not evidence of recent funding or Series B-or-earlier eligibility. It must not be mixed with the collector sample when reporting population precision, recall or source coverage. Company pages are vendor claims, not independent product validation. Current descriptions postdate the archived October 9 collector snapshot and are intended only for this development exercise.

Funding events remain separate from business descriptions. SEC sold amounts are retained only within original archived events, never promoted to round sizes. Charter Space has a company-announced September 30 Seed round. Kastle has a company-supported Series A but no independently confirmed date in this pass. Other stage information remains Unknown even when unverified archived headlines assert a stage. No current open raise is established.

ClearOffice and Metaview have supported company descriptions but their exact SEC issuer associations require additional identity diligence. Their descriptions can be reviewed; do not treat their filing-to-brand matches as confirmed financing evidence. Twenty Technologies (twenty.io) is distinct from Twenty CRM. Roots Automation/Bevaya is one company, supported by its May 28 company release.

The build rejects overlaps with the prior exclusion registry, F1, U5 and D6 using company aliases, SEC CIKs, source URLs and known official domains. Unknown aliases can still evade these checks. All prior files remain unchanged. This packet is development-only, not a new test. Do not retrain on F1/U5 or change their original results.

Next: obtain labels, check label consistency, inspect class/source balance, then run a versioned development experiment with company-grouped cross-validation. A separate future untouched test is needed to evaluate changes; do not advertise development metrics as final-test improvement. Preserve the user's single-reviewer decision.

Build once from the repository root: `python research/scripts/prepare_development_expansion.py`. It uses existing research dependencies and refuses to overwrite the saved output.
''')
    save(OUT/'manifest.json',{'version':packet['version'],'files_sha256':{p.name:digest(p) for p in sorted(OUT.iterdir()) if p.is_file()},'builder_sha256':digest(Path(__file__))})
    print(json.dumps({'output':str(OUT),'records':24,'overlap_count':0,'unlabeled':24}))

def render(records):
    esc=html.escape
    cards=[]
    for i,r in enumerate(records):
        links=' · '.join(f'<a href="{esc(u,quote=True)}" target="_blank" rel="noopener noreferrer">{esc(label)}</a>' for label,u in [('Company source',r['website'])]+[('Identity source',u) for u in r['additional_source_urls']])
        funding='Recent funding and stage not assessed.' if r['source_group']=='targeted-discovery' else 'Archived funding signal; financing details need separate verification.'
        if r['funding']['announcement_date']:funding='Company-announced Seed round: September 30, 2026.'
        if r['review_id']=='D7-017':funding='Company site supports Series A; announcement date not confirmed here.'
        options='<option value="">Choose…</option>'+''.join(f'<option>{x}</option>' for x in ['High','Medium','Low','Unknown'])
        cards.append(f'''<article data-batch="{i//8+1}"><div class="eyebrow">{r['review_id']} · {esc(r['source_group'])}</div><h2>{esc(r['company'])}</h2><p>{esc(r['description'])}</p><p class="links">{links}</p><details><summary>Identity and funding notes</summary><p>{esc(r['identity_note'])}</p><p>{esc(funding)}</p></details><div class="fields"><label>Capability fit<select data-field="public_fit">{options}</select></label><label>Interest in exploring (optional)<select data-field="strategic_priority">{options}</select></label></div><label>Reason or possible workflow<textarea data-field="reviewer_note" rows="2" placeholder="A short sentence is enough"></textarea></label></article>''')
    payload=json.dumps([{'review_id':r['review_id'],'company':r['company']} for r in records]).replace('<','\\u003c')
    doc='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Venture Sourcing Lab — Development Review</title><style>
:root{font-family:Inter,ui-sans-serif,system-ui,sans-serif;color:#182b32;background:#eef2f1}*{box-sizing:border-box}body{margin:0}main{max-width:900px;margin:auto;padding:40px 22px 80px}header{margin-bottom:28px}h1{font-size:clamp(30px,5vw,46px);letter-spacing:-1.5px;margin:12px 0}h2{font-size:23px;margin:9px 0}.eyebrow{font-size:12px;text-transform:uppercase;letter-spacing:1px;color:#426a66;font-weight:700}p{line-height:1.65}.intro{font-size:18px;max-width:720px}.guide{background:#dfeae6;border-radius:16px;padding:20px;margin:24px 0}.guide p{margin:6px 0}nav{display:flex;gap:8px;flex-wrap:wrap;margin:22px 0}button{font:inherit;border:1px solid #b3c7c1;border-radius:10px;padding:11px 16px;background:white;color:#193f35;cursor:pointer}button[aria-pressed=true],.primary{background:#1d5145;color:white;border-color:#1d5145}article{background:white;border:1px solid #d7e1de;border-radius:18px;padding:25px;margin:18px 0}a{color:#246b59;text-underline-offset:3px}.links,details{font-size:14px}summary{cursor:pointer;color:#44655d}label{display:block;font-size:14px;font-weight:600}select,textarea{display:block;font:inherit;width:100%;padding:11px;border:1px solid #b9c9c4;border-radius:9px;margin:7px 0 16px;background:white;color:#182b32}.fields{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:20px}.bottom{position:sticky;bottom:10px;background:#e9f0edef;border:1px solid #b9c9c4;padding:14px;border-radius:13px;display:flex;align-items:center;justify-content:space-between;gap:12px}small{line-height:1.5} @media(max-width:550px){.fields{grid-template-columns:1fr;gap:0}article{padding:20px}.bottom{position:static;display:block}.bottom button{margin-top:12px}}@media print{nav,.bottom,select,textarea{display:none}article{display:block!important;break-inside:avoid}main{padding:0}}
</style></head><body><main><header><div class="eyebrow">Venture Sourcing Lab · Development review · October 14, 2026</div><h1>What can these companies help with?</h1><p class="intro">24 new examples, eight at a time. Start with batch 1. Rate their documented fit for insurance back-office automation, related insurtech, or AI in employee benefits.</p></header><section class="guide"><p><b>High</b> — Direct, supported fit. <b>Medium</b> — Adjacent capability with a concrete plausible workflow. <b>Low</b> — No supported fit. <b>Unknown</b> — Not enough information.</p><p>For capability fit, ignore funding and whether you already have an internal solution. Put purchasing interest or existing-tool concerns in the separate optional field.</p><p>You can simply reply in our conversation: <b>Company — rating — short reason</b>. If using this form, download your answers before closing; entries are not saved automatically.</p><small>Descriptions paraphrase company websites checked October 14. These are company claims. This deliberately selected development batch is not a performance test. Discovery examples are not claimed to be recently funded.</small></section><nav aria-label="Review batch"><button type="button" data-page="1" aria-pressed="true">1 · Insurance & benefits</button><button type="button" data-page="2" aria-pressed="false">2 · SEC examples</button><button type="button" data-page="3" aria-pressed="false">3 · News examples</button></nav>'''+''.join(cards)+'''<div class="bottom"><span id="progress" aria-live="polite">0 / 24 capability ratings entered</span><button type="button" class="primary" id="download">Download my answers</button></div><p><small>SEC securities amounts sold are not confirmed round sizes. Stage and recent-funding checks are separate from this review. No current open raises are confirmed.</small></p></main><script>
const records=PAYLOAD;
const articles=[...document.querySelectorAll('article')];
function show(n){articles.forEach(a=>a.hidden=a.dataset.batch!==String(n));document.querySelectorAll('[data-page]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.page===String(n))));}
document.querySelectorAll('[data-page]').forEach(b=>b.addEventListener('click',()=>show(b.dataset.page)));show(1);
function answers(){return records.map((r,i)=>({...r,...Object.fromEntries([...articles[i].querySelectorAll('[data-field]')].map(el=>[el.dataset.field,el.value||null]))}));}
document.addEventListener('change',()=>{document.getElementById('progress').textContent=answers().filter(r=>r.public_fit).length+' / 24 capability ratings entered';});
document.getElementById('download').addEventListener('click',()=>{const result={version:'d7-development-expansion-v1',purpose:'development_only',labels_frozen:false,records:answers()};const url=URL.createObjectURL(new Blob([JSON.stringify(result,null,2)],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download='d7-review-answers.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);});
</script></body></html>'''.replace('PAYLOAD',payload)
    (OUT/'review.html').write_text(doc)

if __name__=='__main__':build()
