"""Run the Unum ranking prototype locally. No network, training or deployment."""
import argparse
from collections import Counter
import hashlib
import html
import json
from pathlib import Path
import sys

from compare_development import portable_predict

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from venture_sourcing.unum_ranking import public_input, rank_public, attach_reviews


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def render_report(result):
    # Avoid embedding raw JSON in executable script contexts.
    payload = json.dumps(result, ensure_ascii=False).replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
    return '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Unum ranking development preview</title>
<style>*{box-sizing:border-box}body{margin:0;background:#f5f6f8;color:#233044;font:15px/1.5 system-ui,sans-serif}main{max-width:1440px;margin:auto;padding:32px 24px}h1{font-size:36px;line-height:1.15;letter-spacing:-1px;margin:10px 0}h2{font-size:20px}p{max-width:1050px}.muted{color:#5a6678}.eyebrow{font-size:12px;font-weight:700;letter-spacing:1.5px;color:#53679a}.steps{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin:24px 0}.card{background:white;border:1px solid #dde2ea;border-radius:14px;padding:20px}.card strong{display:block;font-size:17px;margin:8px 0}.number{color:#7183a6;font-size:12px;font-weight:700}.controls{display:flex;gap:14px;flex-wrap:wrap;align-items:end;margin:20px 0}label{display:grid;gap:5px;font-size:12px;font-weight:600}select,input{font:inherit;font-size:14px;border:1px solid #cbd3df;border-radius:7px;padding:9px;background:white;color:#233044}input{width:250px}.scroll{overflow:auto;background:white;border:1px solid #dde2ea;border-radius:12px}table{border-collapse:collapse;width:100%;min-width:1040px}th,td{text-align:left;padding:15px 12px;border-bottom:1px solid #e5e9ef;vertical-align:top}th{font-size:12px;color:#58667b;background:#edf1f6}td{font-size:13px}td:nth-child(2){width:25%}td:nth-child(3){width:27%}td:nth-child(5){width:29%}a{color:#315eac}.tag{display:inline-block;padding:3px 8px;background:#edf1f6;border-radius:5px;font-size:12px;font-weight:650}.high{background:#e3f0e8}.low{background:#eceef2}.medium{background:#fff0cd}.unknown{background:#f0ebf8}details{margin-top:8px}summary{cursor:pointer;color:#315eac}blockquote{margin:8px 0;border-left:2px solid #c4cddd;padding-left:9px}.notice{padding:12px 16px;border-left:3px solid #b18c3f;background:#fff8e9}#count{font-size:13px;color:#566276}@media(max-width:720px){.steps{grid-template-columns:1fr}h1{font-size:29px}main{padding:24px 16px}}</style></head><body><main>
<div class="eyebrow">VENTURE SOURCING LAB / RESEARCH PREVIEW / V0.4.1</div>
<h1>Relevant capability. Separate Unum judgment.</h1>
<p class="muted">Insurance back-office automation, related InsurTech and AI for employee benefits. A capability match starts research; your judgment records whether it is useful for Unum.</p>
<div class="notice"><strong>Development demonstration, not a new accuracy result.</strong> These 100 companies were already in development. Fifteen descriptions were refreshed and have new ratings. The learned model was previously fitted on 95 of these companies. This page is not the deployed search website.</div>
<div class="steps"><div class="card"><span class="number">01 / PUBLIC EVIDENCE</span><strong>Identify a workflow</strong>Read sourced company descriptions. Show matched terms and flag adjacent markets or missing evidence. Funding headlines cannot establish capability.</div><div class="card"><span class="number">02 / LEARNED SIGNAL</span><strong>Order within evidence groups</strong>The existing TF-IDF classifier supplies an old-scope score from 0 to 3. It is only a tie-break signal within each group, not a probability of strategic fit.</div><div class="card"><span class="number">03 / HUMAN CONTEXT</span><strong>Keep your decision visible</strong>Your High, Medium and Low ratings stay separate. Vendor overlap, business demand and prior diligence are not inferred from company websites.</div></div>
<h2>Inspect the ranking</h2><p class="muted">Public rank remains independent of new ratings. Switch to the review board to group your decisions. Financing eligibility has not been reassessed.</p>
<div class="controls"><label>View<select id="view"><option value="public">Public capability ranking</option><option value="review">Reviewer decision board</option></select></label><label>Reviewer rating<select id="rating"><option value="all">All companies</option><option>High</option><option>Medium</option><option>Low</option><option>Unknown</option><option>Not reviewed under v0.4</option></select></label><label>Capability evidence<select id="tier"><option value="all">All evidence groups</option></select></label><label>Find a company<input id="query" placeholder="Company or description"></label></div><p id="count"></p>
<div class="scroll"><table><thead><tr><th>Public rank</th><th>Company</th><th>Capability evidence</th><th>Legacy ML<br>0–3 signal</th><th>Your Unum judgment</th></tr></thead><tbody id="rows"></tbody></table></div>
<section class="card" style="margin-top:24px"><h2>What this prototype does and does not measure</h2><p>The evidence groups are explicit screening rules, not a newly trained classifier. They can miss synonyms and complex context. The existing classifier retains its earlier training and scope; its scores are not calibrated probabilities. Your 15 ratings informed development and cannot be used to claim fresh-test improvement.</p><p>The next performance comparison must use new companies after the revised method is frozen. Report precision, recall, F1 and ranking quality for the automated output separately from human-assisted decisions. A model using public descriptions cannot be expected to know private vendor or prior-diligence considerations.</p><p>Source text is a mix of company excerpts and analyst paraphrases. Highlighted spans come from supplied descriptions, not independently validated customer relationships. Missing descriptions stay in the enrichment group. SEC securities amounts sold do not establish venture stage, round size or an open raise.</p></section>
<script id="data" type="application/json">''' + payload + '''</script><script>
const data=JSON.parse(document.getElementById('data').textContent);const el=id=>document.getElementById(id);
const esc=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
for(const tier of data.ranking_order){const o=document.createElement('option');o.value=tier;o.textContent=tier;el('tier').append(o)}
function draw(){let rows=data.records.filter(r=>(el('rating').value==='all'||r.unum_review.status===el('rating').value)&&(el('tier').value==='all'||r.capability.status===el('tier').value)&&(r.company+' '+r.description).toLowerCase().includes(el('query').value.toLowerCase()));
if(el('view').value==='review'){const order={'High':0,'Medium':1,'Not reviewed under v0.4':2,'Unknown':3,'Low':4};rows.sort((a,b)=>order[a.unum_review.status]-order[b.unum_review.status]||a.public_rank-b.public_rank)}
el('count').textContent=rows.length+' of '+data.records.length+' companies shown. '+data.reviewed_count+' have v0.4 reviewer judgments. '+(el('view').value==='review'?'Grouped by human decision; this is not model performance.':'Ordered by evidence group, then the legacy learned signal.');
el('rows').innerHTML=rows.map(r=>{const snippets=[...new Set(Object.values(r.capability.evidence).flat().map(h=>h.snippet))].slice(0,4);return '<tr><td>'+r.public_rank+'</td><td><strong>'+esc(r.company)+'</strong><p>'+esc(r.description||'Description unavailable')+'</p>'+(r.capability.source_url?'<a target="_blank" rel="noopener noreferrer" href="'+esc(r.capability.source_url)+'">Company source</a>':'No sourced description')+'</td><td><span class="tag">'+esc(r.capability.status)+'</span><p>'+esc(r.capability.reason)+'</p><details><summary>Why this group?</summary>'+snippets.map(s=>'<blockquote>'+esc(s)+'</blockquote>').join('')+'<p>'+esc(r.capability.limitations.join(' '))+'</p></details></td><td>'+(r.legacy_model_score===null?'Not scored':r.legacy_model_score.toFixed(3))+'</td><td><span class="tag '+esc(r.unum_review.status.toLowerCase())+'">'+esc(r.unum_review.status)+'</span><p>'+esc(r.unum_review.reason_verbatim||'Internal fit unknown. No v0.4 judgment supplied.')+'</p></td></tr>'}).join('')}
for(const id of ['view','rating','tier','query'])el(id).addEventListener('input',draw);draw();
</script></main></body></html>'''


def run(out):
    if out.exists():
        raise ValueError('Output already exists; choose a new directory to preserve this run.')
    inputs = {
        'config': ROOT/'config/unum_ranking_v0_4_1.json',
        'development': ROOT/'outputs/development_2026-10-06/development-dataset.json',
        'calibration_packet': ROOT/'outputs/unum_calibration_2026-10-13/review-packet.json',
        'calibration_labels': ROOT/'outputs/unum_calibration_labels_2026-10-13/labels.json',
        'legacy_model': ROOT/'outputs/description_first_2026-10-09/revision-model.json',
        'ranker_code': ROOT/'src/venture_sourcing/unum_ranking.py',
        'runner_code': Path(__file__),
    }
    config, rows = read(inputs['config']), read(inputs['development'])['records']
    packet, labels, model = read(inputs['calibration_packet']), read(inputs['calibration_labels']), read(inputs['legacy_model'])
    if packet['rubric_version'] != config['scope_version'] or labels['rubric_version'] != config['scope_version']:
        raise ValueError('Rubric mismatch')
    updates = {r['original_review_id']: r for r in packet['records']}
    if len(updates) != len(packet['records']) or set(updates) - {r['review_id'] for r in rows}:
        raise ValueError('Calibration identities do not match development data')
    public_rows = []
    for row in rows:
        update = updates.get(row['review_id'])
        features = dict(row['features'])
        if update:
            features['product_description'] = update['description']
        # Explicitly drop all historical labels, predictions, notes and headlines.
        public_rows.append({'review_id': row['review_id'], 'company': row['company'],
                            'features': {'product_description': features.get('product_description', ''), 'industry': features.get('industry', '')},
                            'description_sourced': True if update else row['description_sourced'],
                            'description_url': update['description_source_url'] if update else row.get('description_url')})
    usable = [(r, public_input(r)) for r in public_rows if public_input(r)]
    texts = ['\n'.join(v for v in [p['industry'], p['description']] if v.strip()) for _, p in usable]
    if model['classes'] != [0, 1, 2] or model['ranking_gain'] != [0, 1, 3]:
        raise ValueError('Unexpected legacy class order or gain')
    probabilities = portable_predict(model, texts)
    learned = {row['review_id']: float(p[1]+3*p[2]) for (row, _), p in zip(usable, probabilities)}
    public = rank_public(public_rows, config, learned)
    combined = attach_reviews(public, labels['records'])
    by_id = {r['review_id']: r for r in public_rows}
    for row in combined:
        row['description'] = by_id[row['review_id']]['features']['product_description']
    result = {'version': config['version'], 'status': config['status'],
              'ranking_order': config['ranking_order'], 'n': len(rows),
              'reviewed_count': len(labels['records']),
              'capability_counts': dict(Counter(r['capability']['status'] for r in combined)),
              'review_counts': dict(Counter(r['unum_review']['status'] for r in combined)),
              'legacy_training_overlap': len(set(model['training_ids']) & {r['review_id'] for r in public_rows}),
              'model_refitted': False, 'new_performance_claim': False,
              'records': combined}
    out.mkdir(parents=True)
    (out/'ranking.json').write_text(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False)+'\n')
    (out/'report.html').write_text(render_report(result))
    manifest = {'version': config['version'], 'inputs_sha256': {str(p.relative_to(ROOT)): sha(p) for p in inputs.values()},
                'outputs_sha256': {p.name: sha(p) for p in [out/'ranking.json', out/'report.html']},
                'new_label_input_to_public_scoring': False, 'new_test_used': False, 'network_calls': False}
    (out/'manifest.json').write_text(json.dumps(manifest, indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k != 'records'}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    run(parser.parse_args().output)
