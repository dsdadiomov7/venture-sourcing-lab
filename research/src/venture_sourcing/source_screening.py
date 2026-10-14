"""Auditable research triage, separate from relevance ranking and live ingestion.

Heuristics create review flags, never delete records or establish funding facts.
Descriptions require analyst-reviewed primary-source identity evidence.
No network requests, model calls, labels, or company-specific rules live here.
"""
import re
from datetime import date, timedelta
from urllib.parse import urlsplit

VERSION = 'source-screening-0.1'


def norm(value):
    return re.sub(r'[^a-z0-9]+', ' ', value.lower()).strip()


def host(url):
    u = urlsplit(url)
    if u.scheme != 'https' or not u.hostname or u.username or u.password:
        raise ValueError('Evidence needs an HTTPS URL without credentials')
    return u.hostname.lower().removeprefix('www.')


def validate_profile(row, profile):
    """Check the structure of a human-researched match, not factual truth of text."""
    if not profile:
        return {'status': 'missing', 'description': None, 'source_url': None}
    website_host = host(profile['website'])
    description_host = host(profile['description_url'])
    linkedin = description_host == 'linkedin.com' and urlsplit(profile['description_url']).path.startswith('/company/')
    if description_host != website_host and not linkedin:
        raise ValueError('Description is neither the matched website nor company LinkedIn')
    if not profile.get('analyst_checked') or not profile.get('description') or len(profile['description'].split()) > 80:
        raise ValueError('Need analyst-checked, concise source paraphrase')
    date.fromisoformat(profile['checked_on'])
    names = {norm(n) for n in [row['company'], *row.get('aliases', [])]}
    anchors = []
    for item in profile.get('identity_evidence', []):
        source_host = host(item['url'])
        if not item.get('excerpt') or len(item['excerpt'].split()) > 25:
            raise ValueError('Identity anchor needs a short source excerpt')
        if item['kind'] == 'legal_name' and source_host == website_host and norm(item['issuer_name']) in names and norm(item['issuer_name']) in norm(item['excerpt']):
            anchors.append('legal_name')
        elif item['kind'] == 'company_profile' and source_host == 'linkedin.com' and urlsplit(item['url']).path.startswith('/company/') and norm(item['issuer_name']) in names and host(item['linked_website']) == website_host:
            anchors.append('company_profile')
        elif item['kind'] == 'primary_announcement' and source_host == website_host and item.get('matches_archived_event') is True and norm(item['issuer_name']) in names:
            anchors.append('primary_announcement')
        elif item['kind'] == 'domain_name' and source_host == website_host and any(n.lower().removeprefix('www.') == website_host for n in [row['company'], *row.get('aliases', [])]):
            anchors.append('domain_name')
    if not anchors:
        return {'status': 'unresolved', 'description': None, 'source_url': None}
    return {'status': 'supported_match', 'identity_basis': sorted(set(anchors)),
            'description': profile['description'], 'source_url': profile['description_url'],
            'checked_on': profile['checked_on'],
            'limitation': 'Analyst-supported identity; no independent registry-to-domain verification or product verification.'}


EVENT_PATTERNS = {
    'contract_or_order': r'\b(?:contracts?|purchase orders?|new orders|deal with)\b',
    'debt_or_project_finance': r'\b(?:senior secured|credit facilit\w*|debt|loans?|project financ\w*|tax equity)\b',
    'public_market_or_acquisition': r'\b(?:pipe financ\w*|public offering|ipo|stock offering|flow.through|business combination|acquisition|acquires)\b',
    'cancelled_or_proposed': r'\b(?:termination|terminated|cancelled|proposed|plans to)\b',
    'donation_or_token_sale': r'\b(?:donation|charit\w*|presale|crypto|tokens?)\b',
}
FINANCING = r'\b(?:series\s+[a-z]|pre[- ]seed|seed|funding round|equity round)\b'
ENTITY_NAME = r'\b(?:fund\s+(?:[ivx]+|\d+)|spv|a series of|solar\s+[ivx\d]+|apartments?|plaza|hotel|property|properties|realty|real estate|yearling package)\b'


def screen_event(event):
    title = event.get('title', '')
    if event.get('kind') == 'sec_filing':
        return {'id': event['id'], 'source_url': event['source_url'],
                'type': 'sec_notice', 'flags': ['stage_not_established_by_form_d'],
                'round_size': None, 'current_open_raise': None,
                'amount_basis': event.get('amount_basis'),
                'note': 'Filing notice only. Securities sold are cumulative, not a confirmed round size.'}
    matches = {k: m.group(0) for k, p in EVENT_PATTERNS.items() if (m := re.search(p, title, re.I))}
    financing = bool(re.search(FINANCING, title, re.I))
    kind = 'mixed_event_needs_review' if matches and financing else 'other_event_candidate' if matches else 'funding_candidate'
    return {'id': event['id'], 'source_url': event['source_url'], 'type': kind,
            'flags': sorted(matches), 'matched_text': matches,
            'round_size': None, 'current_open_raise': None,
            'note': 'Headline triage only; original evidence retained. No funding fact inferred.'}


def screen_company(row, profile=None, as_of='2026-10-14'):
    description = validate_profile(row, profile)
    events = [screen_event(e) for e in row['records']]
    hints = [m.group(0) for n in [row['company'], *row.get('aliases', [])] for m in re.finditer(ENTITY_NAME, n, re.I)]
    reasons = []
    if hints:
        reasons.append('possible_vehicle_or_asset_name')
    if description['status'] != 'supported_match':
        reasons.append('description_or_identity_unresolved')
    if any(e['flags'] and e['type'] != 'sec_notice' for e in events):
        reasons.append('event_type_needs_review')
    latest = max((e.get('date', '') for e in row['records']), default='')
    cutoff = date.fromisoformat(as_of) - timedelta(days=90)
    recent = bool(latest and cutoff <= date.fromisoformat(latest) <= date.fromisoformat(as_of))
    # Only explicitly reviewed company announcements can establish stage here.
    funding = (profile or {}).get('funding_evidence')
    stage = 'Unknown'
    funding_status = 'unverified'
    if funding and description['status'] == 'supported_match':
        if host(funding['url']) != host(profile['website']) or not funding.get('analyst_checked'):
            raise ValueError('Funding evidence must be an analyst-checked company source')
        stage = funding['stage']
        if stage not in ['Pre-seed','Seed'] + [f'Series {s}' for s in 'ABCDEFGH']:
            raise ValueError('Unrecognized source-supported stage')
        funding_status = 'company_announced_round'
        recent = cutoff <= date.fromisoformat(funding['announced_on']) <= date.fromisoformat(as_of)
    eligible = 'supported_recent_early_round' if recent and stage in ['Pre-seed','Seed','Series A','Series B'] else 'outside_preferred_stage' if stage != 'Unknown' and stage not in ['Pre-seed','Seed','Series A','Series B'] else 'needs_verification'
    if not recent:
        eligible = 'outside_recency_window_or_missing_date'
    if stage == 'Unknown':
        reasons.append('funding_stage_unknown')
    # Relevance review is allowed even when funding is unverified, in a discovery lane.
    return {'stable_company_id': row['stable_company_id'], 'company': row['company'],
            'source_group': row['source_group'], 'profile': description, 'events': events,
            'name_hints': sorted(set(hints)), 'review_reasons': reasons,
            'entity_status': 'operating_company_supported' if description['status'] == 'supported_match' else 'unverified',
            'funding': {'stage': stage, 'status': funding_status, 'eligibility': eligible,
                        'latest_stored_signal_date': latest, 'current_open_raise': None,
                        'evidence': funding},
            'ready_for_relevance_review': description['status'] == 'supported_match',
            'excluded': False}
