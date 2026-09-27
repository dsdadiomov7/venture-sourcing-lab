"""Windowed discovery and conservative, explicitly provisional duplicate auditing."""
import hashlib
import re
from collections import Counter, defaultdict
from datetime import date, timedelta
from .focused_study import eligibility
from .normalize import normalize_company_name

TOPICS = {
    'insurance_focus': '("life insurance" OR "health insurance" OR insurtech)',
    'payer': '("health plan" OR payer OR "health insurer")',
    'underwriting': '(insurance OR insurer) (underwriting OR "risk assessment")',
    'claims': '(insurance OR insurer OR payer) (claims OR fraud)',
    'distribution': '(insurance OR insurer) (broker OR distribution OR agent)',
    'administration': '(insurance OR insurer) ("policy administration" OR software OR platform)',
    'benefits': '("employee benefits" OR "benefits administration" OR "benefits navigation")',
    'disability': '("disability insurance" OR "leave management" OR "return to work")',
    'health_finance': '("health insurance" OR payer OR "health plan") (payments OR enrollment OR data)',
    'life_technology': '("life insurer" OR "life insurance") (technology OR startup OR platform)',
    'insurance_market': '(insurance OR insurtech)',
    'broad_controls': '',
}
FUNDING = '(raises OR raised OR secures OR funding OR "series a" OR "series b" OR seed)'


def windows(as_of, days=90, window_days=15):
    if days < 1 or window_days < 1: raise ValueError('Window lengths must be positive')
    end = date.fromisoformat(as_of)
    start = end - timedelta(days=days-1)
    while start <= end:
        stop = min(start + timedelta(days=window_days-1), end)
        yield start, stop
        start = stop + timedelta(days=1)


def query_plan(as_of, days=90, window_days=15):
    plan = []
    for topic, terms in TOPICS.items():
        for start, stop in windows(as_of, days, window_days):
            # Pad boundaries; enforce exact inclusive dates when parsing RSS items.
            funding = '(raises OR secures) ("series a" OR "series b" OR seed)' if topic=='broad_controls' else FUNDING
            query = f'{terms} {funding} after:{start-timedelta(days=1)} before:{stop+timedelta(days=1)}'.strip()
            plan.append({'query_id':f'{topic}:{start}:{stop}', 'topic':topic,
                         'start':str(start), 'end':str(stop), 'query':query})
    return plan


def title_key(row):
    title = row['title']
    suffix = ' - ' + row.get('publisher', '')
    if row.get('publisher') and title.endswith(suffix): title = title[:-len(suffix)]
    return re.sub(r'[^a-z0-9]+', ' ', title.lower()).strip()


def financing_signal(title):
    """Screening heuristic only; neither a verified financing nor an equity gate."""
    return bool(re.search(
        r'\bseries\s+[a-z]\b|\bpre[- ]?seed\b|\bseed (?:round|funding|financing)\b|'
        r'\b(?:funding|financing|investment) round\b|'
        r'\b(?:raises?|raised|secures?|closes?|lands?|bags?)\b.{0,100}'
        r'(?:[$€£]\s*\d|\d[\d.,]*\s*(?:million|billion|mn|mln)\b)', title, re.I))


def audit(records, thesis, as_of):
    title_groups, round_groups = defaultdict(list), defaultdict(list)
    for row in records:
        title_groups[title_key(row)].append(row['id'])
        company = normalize_company_name(row.get('company_name',''))
        # Company/stage over the full 90 days intentionally merges possible extensions.
        # Unresolved names use normalized headline; never claim these are unique firms.
        key = f'{company}|{row["stage"]}' if company else 'unresolved|' + title_key(row)
        row['provisional_round_group'] = hashlib.sha256(key.encode()).hexdigest()[:20]
        row['sampling_scope'] = 'focus' if any(t != 'broad_controls' for t in row['discovery_queries']) else 'control'
        row['eligibility'] = eligibility(row, thesis, as_of)
        row['headline_financing_signal'] = financing_signal(row['title'])
        round_groups[row['provisional_round_group']].append(row['id'])
    return {
        'unique_discovery_urls':len(records),
        'normalized_headline_groups':len(title_groups),
        'repeated_headline_records':sum(len(g)-1 for g in title_groups.values()),
        'provisional_round_groups':len(round_groups),
        'provisional_named_companies':len({normalize_company_name(r['company_name']) for r in records if r['company_name']}),
        'unresolved_company_records':sum(not r['company_name'] for r in records),
        'scope_counts':dict(Counter(r['sampling_scope'] for r in records)),
        'eligibility_counts':dict(Counter(r['eligibility']['status'] for r in records)),
        'focus_eligibility_counts':dict(Counter(r['eligibility']['status'] for r in records if r['sampling_scope']=='focus')),
        'headline_financing_candidates':sum(r['headline_financing_signal'] for r in records),
        'focus_financing_candidates':sum(r['headline_financing_signal'] for r in records if r['sampling_scope']=='focus'),
        'human_labels':0, 'verified_company_rounds':0,
        'caveat':'Queries are convenience samples. Focus query membership is not verified sector fit. Company extraction and round groups require human resolution; unresolved headlines can still duplicate named companies. No count here establishes relevant companies or training examples.'
    }
