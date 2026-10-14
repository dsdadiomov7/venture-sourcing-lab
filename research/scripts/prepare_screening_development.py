"""Prepare post-test development inputs without reading completed-test labels.

Run from repository root:
python research/scripts/prepare_screening_development.py --output research/outputs/screening_development_2026-10-14
Output must be new. Uses the archived October 9 frame, not a live refresh.
"""
import argparse
from collections import Counter
import copy
import hashlib
import html
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
from venture_sourcing.source_screening import screen_company, host, VERSION
from compare_development import identity_keys, legal_name

INPUTS = {
    'frame': 'outputs/final_review_2026-10-09/selection.json',
    'registry': 'outputs/final_test_boundary_2026-10-06/registry.json',
    'f1': 'outputs/final_review_2026-10-09/review-packet.json',
    'u5': 'outputs/unum_fresh_review_2026-10-13/review-packet.json',
    'profiles': 'data/enrichment/screening_development_2026-10-14.json',
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False)+'\n')


def row_keys(row, profile=None):
    adapted = {'company': row['company'], 'source_urls': row['source_urls'], 'features': {},
               'description_sourced': bool(profile), 'description_url': profile.get('description_url') if profile else None}
    return set(identity_keys(adapted)) | {('name', legal_name(n)) for n in row.get('aliases', [])}


def prepare(inputs):
    keys = {tuple(k) for r in inputs['registry']['records'] for k in r['identity_keys']}
    protected_ids = set()
    for packet in [inputs['f1'], inputs['u5']]:
        for row in packet['records']:
            protected_ids.add(row['stable_company_id'])
            keys.update(identity_keys(row))
            keys.update(('name',legal_name(n)) for n in row.get('aliases', []))
    profiles = {r['stable_company_id']: r for r in inputs['profiles']['profiles']}
    if len(profiles) != len(inputs['profiles']['profiles']):
        raise ValueError('Duplicate profile IDs')
    rows = copy.deepcopy(inputs['frame']['reconciled_candidates'])
    excluded = []
    remaining = {}
    for row in rows:
        overlaps = row_keys(row, profiles.get(row['stable_company_id'])) & keys
        if row['stable_company_id'] in protected_ids or overlaps:
            excluded.append({'stable_company_id':row['stable_company_id'],'company':row['company'],'matching_keys':sorted(overlaps)})
        else:
            remaining[row['stable_company_id']] = row
    # Any enriched alias can uncover a prior-reviewed company; stop, don't bypass.
    for sid in profiles:
        if sid not in remaining:
            raise ValueError(f'Profile overlaps prior work or is absent from frame: {sid}')
    merges=[]
    for decision in inputs['profiles']['merges']:
        ids=decision['member_ids']
        if not decision.get('analyst_checked') or len(set(ids))<2 or any(i not in remaining for i in ids):
            raise ValueError('Merge requires distinct, available, reviewed members')
        if not decision.get('excerpt') or host(decision['evidence_url']) not in {'linkedin.com', *[host(profiles[i]['website']) for i in ids if i in profiles]}:
            raise ValueError('Merge needs primary evidence')
        members=[remaining[i] for i in ids]
        merged=copy.deepcopy(members[0])
        merged['stable_company_id']='dev:'+hashlib.sha256('|'.join(sorted(ids)).encode()).hexdigest()[:16]
        merged['company']=decision['canonical_company']
        merged['aliases']=sorted({n for r in members for n in [r['company'],*r.get('aliases',[])]})
        merged['source_urls']=sorted({u for r in members for u in r['source_urls']})
        merged['records']=list({r['id']:r for member in members for r in member['records']}.values())
        merged['source_group']='SEC-containing' if any(r['kind']=='sec_filing' for r in merged['records']) else 'news-only'
        merged['member_ids']=ids
        selected_profiles=[profiles[i] for i in ids if i in profiles]
        if len(selected_profiles)!=1:
            raise ValueError('Resolve conflicting profile evidence before merging')
        profile=copy.deepcopy(selected_profiles[0])
        if row_keys(merged,profile)&keys:
            raise ValueError('Enriched alias merge crosses the prior-review boundary')
        for i in ids:
            remaining.pop(i);profiles.pop(i,None)
        profiles[merged['stable_company_id']]=profile
        remaining[merged['stable_company_id']]=merged
        merges.append({**decision,'development_company_id':merged['stable_company_id']})
    audit=[];packet=[]
    seen_profile_keys=set()
    for sid,row in sorted(remaining.items()):
        profile=profiles.get(sid)
        result=screen_company(row,profile)
        audit.append({'stable_company_id':sid,'company':row['company'],'source_group':row['source_group'],
                      'review_reasons':result['review_reasons'],'name_hints':result['name_hints'],
                      'event_types':dict(Counter(e['type'] for e in result['events'])),
                      'event_flags':sorted({f for e in result['events'] for f in e['flags']}),
                      'funding_eligibility':result['funding']['eligibility'],
                      'ready_for_relevance_review':result['ready_for_relevance_review'],'excluded':False})
        if not profile:
            continue
        if not result['ready_for_relevance_review']:
            raise ValueError(f'Selected profile lacks supported identity: {sid}')
        new_keys=row_keys(row,profile)
        if new_keys & (keys|seen_profile_keys):
            raise ValueError('Duplicate or prior-reviewed identity after enrichment')
        seen_profile_keys.update(new_keys)
        packet.append({'company_id':sid,'company':row['company'],'aliases':row.get('aliases',[]),
                       'source_group':row['source_group'],'source_urls':row['source_urls'],
                       'original_member_ids':row.get('member_ids',[sid]),
                       'features':{'product_description':result['profile']['description']},
                       'description_url':result['profile']['source_url'],'description_sourced':True,
                       'identity_evidence':profile['identity_evidence'],'description_checked_on':profile['checked_on'],
                       'identity_status':result['profile']['status'],'limitations':profile['limitations'],
                       'funding':result['funding'],'screened_events':result['events'],
                       'selection_reason':profile['selection_reason']})
    # Deterministic neutral order, never model-score order.
    packet.sort(key=lambda r:hashlib.sha256(('development-20261014|'+r['company_id']).encode()).hexdigest())
    for i,r in enumerate(packet,1):r['review_id']=f'D6-{i:03}'
    reasons=Counter(reason for r in audit for reason in r['review_reasons'])
    summary={'original_frame_companies':len(rows),'prior_review_exclusions':len(excluded),
             'unseen_before_alias_merges':len(rows)-len(excluded),'supported_alias_merges':len(merges),
             'remaining_development_candidates':len(audit),'source_counts':dict(Counter(r['source_group'] for r in audit)),
             'flag_counts_not_mutually_exclusive':dict(reasons),
             'ready_for_relevance_review':len(packet),'review_batch_sources':dict(Counter(r['source_group'] for r in packet)),
             'company_supported_recent_early_rounds':sum(r['funding_eligibility']=='supported_recent_early_round' for r in audit),
             'automatic_deletions':0,'human_relevance_labels_available':0,'new_model_trained':False,
             'note':'Counts describe this archived development frame and purposeful enrichment pass, not model accuracy or live collector coverage.'}
    return summary,audit,packet,excluded,merges


def render(packet, summary):
    esc=html.escape
    def link(url,label):return f'<a href="{esc(url,quote=True)}" target="_blank" rel="noopener noreferrer">{esc(label)}</a>'
    cards=[]
    for r in packet:
        events='; '.join(sorted({e['type'].replace('_',' ') for e in r['screened_events']}))
        funding=r['funding']
        funding_text=f"Stage: {funding['stage']}. " + ('Company announcement supports a recent early round.' if funding['eligibility']=='supported_recent_early_round' else 'Funding eligibility still needs verification.')
        sources=' · '.join(link(u,f'Signal {i+1}') for i,u in enumerate(r['source_urls']))
        anchors=' · '.join(link(e['url'],'Identity evidence') for e in r['identity_evidence'])
        evidence=funding.get('evidence')
        more=(f'<p>{esc(evidence["note"])} {link(evidence["url"],"Company announcement")}</p>' if evidence else '')
        cards.append(f'<article><div class="tag">{esc(r["review_id"])} · {esc(r["source_group"])}</div><h2>{esc(r["company"])}</h2><p class="description">{esc(r["features"]["product_description"])}</p><p>{link(r["description_url"],"Company description")} · Checked {esc(r["description_checked_on"])} · {anchors}</p><div class="funding"><strong>{esc(funding_text)}</strong><p>{esc(events)}. SEC securities sold are not confirmed round sizes. An announcement does not establish an open raise.</p>{more}</div><details><summary>Evidence and identity notes</summary><p>{sources}</p><p>{esc(" ".join(r["limitations"]))}</p></details><p class="response">Your public-fit rating: High / Medium / Low / Unknown<br><span>Optional: which workflow, and why?</span></p></article>')
    return '<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Next model development — 8 company review</title><style>body{margin:0;background:#f3f5f6;color:#162c35;font:16px/1.6 system-ui,sans-serif}main{max-width:850px;margin:48px auto;padding:0 22px}h1{font-size:40px;line-height:1.15;letter-spacing:-1.2px}h2{margin:8px 0;font-size:26px}.eyebrow,.tag{font-size:12px;letter-spacing:1px;text-transform:uppercase;color:#526b71}.intro,article{background:white;border:1px solid #dbe3e5;border-radius:16px;padding:26px;margin:22px 0}.description{font-size:19px}.funding{background:#f0f6f5;border-radius:10px;padding:14px;font-size:14px}.funding p{margin:6px 0}a{color:#086d75;text-underline-offset:3px}.response{border-top:1px solid #dde5e6;padding-top:18px;font-weight:650}.response span,footer{font-size:14px;font-weight:400;color:#52636a}details{margin-top:15px}li{margin:8px 0}@media print{body{background:white}main{margin:0}article{break-inside:avoid}details{display:block}}</style><main><div class="eyebrow">Venture Sourcing Lab · Development D6</div><h1>Better evidence.<br>A smaller review.</h1><div class="intro"><p><strong>Eight companies, each with a sourced description.</strong> This is development material for improving the next model. It is not a new accuracy test, and it does not change your completed reviews.</p><p>Rate the company’s documented capability for insurance back-office automation, related InsurTech or AI in employee benefits. Keep funding and personal vendor preference separate.</p><ul><li><strong>High:</strong> clear, supported fit to a core workflow.</li><li><strong>Medium:</strong> a concrete capability could transfer to a specific insurance or benefits workflow; explain the connection.</li><li><strong>Low:</strong> enough information to judge, but no meaningful fit.</li><li><strong>Unknown:</strong> insufficient evidence to judge.</li></ul><p>Some examples are deliberately outside the target market. Do not assume that every selected company should be relevant. No suggested labels or model predictions are shown.</p><p><strong>To return your review:</strong> reply in the conversation with each D6 ID and its rating. Add a short reason for Medium, or whenever the fit is unclear. No Terminal commands needed.</p></div>'+''.join(cards)+'<footer><p>Purposeful development selection from the October 9, 2026 archived collector frame. Descriptions checked October 14, 2026. Five companies have SEC signals; three are news-only. Matching relies on public company identity evidence and archived filing metadata. It is not an independent registry audit.</p><p>No model was trained or deployed in this step. This batch alone is too small for a performance claim. Completed F1 and U5 tests remain unchanged.</p></footer></main></html>'


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--output',type=Path,required=True);args=parser.parse_args()
    if args.output.exists():raise ValueError('Preserve prior outputs; choose a new directory')
    inputs={k:json.loads((ROOT/p).read_text()) for k,p in INPUTS.items()}
    summary,audit,packet,excluded,merges=prepare(inputs)
    args.output.mkdir(parents=True)
    save(args.output/'quality-audit.json',{'version':VERSION,'summary':summary,'records':audit,'prior_review_exclusions':excluded,'identity_merges':merges})
    save(args.output/'development-packet.json',{'version':'unum-development-d6-2026-10-14','purpose':'development_only_not_holdout','selection':inputs['profiles']['selection'],'records':packet})
    save(args.output/'labels-template.json',{'version':'unum-development-d6-2026-10-14','packet_sha256':sha(args.output/'development-packet.json'),'reviewer_count':1,'labels_frozen':False,'records':[{'review_id':r['review_id'],'company':r['company'],'public_fit':None,'workflow':None,'reason':None} for r in packet]})
    (args.output/'review.html').write_text(render(packet,summary))
    save(args.output/'manifest.json',{'screening_version':VERSION,'inputs_sha256':{p:sha(ROOT/p) for p in INPUTS.values()},'code_sha256':{p:sha(ROOT/p) for p in ['src/venture_sourcing/source_screening.py','scripts/prepare_screening_development.py']},'outputs_sha256':{p.name:sha(p) for p in sorted(args.output.iterdir())},'as_of':'2026-10-14','live_site_modified':False,'completed_test_labels_read':False,'new_model_trained':False})
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
