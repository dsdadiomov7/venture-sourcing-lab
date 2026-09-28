"""Company-level review views over immutable source records, with provisional links."""
import hashlib
import random
import re
from collections import Counter, defaultdict
from .sec import normalized_name
from .focused_study import fingerprint


def reviewable_news(row):
    """Keep obvious non-financing headlines and unresolved subjects out of this pilot."""
    title = row.get('title', '').lower()
    name = row.get('company_name', '').lower()
    if re.search(r'earnings call|eps guidance|raises? (?:(?:minimum )?starting|minimum) pay|insurance capacity|across \d+ deals', title):
        return False
    if ':' in name or '[' in name or len(name.split()) > 6 or re.search(r'\bmodels\b|startup founded|global fintech', name):
        return False
    return bool(row.get('headline_financing_signal'))


def company_groups(dataset):
    rows = {r['id']: r for r in dataset['records']}
    if len(rows) != len(dataset['records']):
        raise ValueError('Duplicate source IDs')
    # SEC identity uses the primary CIK. A shared name never merges different CIKs.
    keys = {rid: ('sec:' + r['cik'] if r.get('cik') else rid)
            for rid, r in rows.items() if r['source_kind'] == 'sec'}
    possible = defaultdict(set)
    for link in dataset.get('candidate_links', []):
        s, n = rows[link['sec_id']], rows[link['news_id']]
        if s.get('cik'):
            possible[normalized_name(n.get('company_name', ''))].add(keys[s['id']])
    for rid, r in rows.items():
        if r['source_kind'] != 'news':
            continue
        name = normalized_name(r.get('company_name', ''))
        matches = possible.get(name, set())
        keys[rid] = (next(iter(matches)) if len(matches) == 1 else
                     'name:' + name if len(name) >= 4 else rid)
    grouped = defaultdict(list)
    for rid, key in keys.items():
        grouped[key].append(rows[rid])
    result = []
    for key, members in sorted(grouped.items()):
        members.sort(key=lambda r: (r['published_date'], r['id']), reverse=True)
        names = sorted({r.get('company_name') for r in members if r.get('company_name')})
        kinds = sorted({r['source_kind'] for r in members})
        stages = sorted({r.get('stage', 'unknown') for r in members})
        flags = ['Company identity and funding event require human verification',
                 'Company website not verified', 'Business description not independently verified']
        if not names: flags.append('Company name unresolved')
        if len(names) > 1: flags.append('Multiple company-name variants')
        if len(kinds) > 1: flags.append('SEC/news name match is provisional; same round not verified')
        if any(len(possible.get(normalized_name(n), set())) > 1 for n in names):
            flags.append('Ambiguous name match to multiple SEC issuers; kept separate')
        if 'unknown' in stages: flags.append('Stage missing in one or more sources')
        if len(set(stages) - {'unknown'}) > 1: flags.append('Different reported stages; may represent different rounds or extraction errors')
        if any(r.get('amendment') for r in members): flags.append('Includes amendments; do not count as new rounds')
        sec = [r for r in members if r['source_kind'] == 'sec']
        if any(r.get('filing_retrieval_status') != 'retrieved' for r in sec):
            flags.append('One or more original SEC documents not retrieved')
        result.append({'review_id': 'company:' + hashlib.sha256(key.encode()).hexdigest()[:16],
                       'group_key': key, 'company': names[0] if names else 'Company name needs verification',
                       'company_names': names, 'identity_verified': False,
                       'source_kinds': kinds, 'source_ids': [r['id'] for r in members],
                       'sources': members, 'flags': flags})
    return result


def prepare_company_review(dataset, thesis, pilot_records, target=50, overlap=15):
    if target != 50 or overlap != 15:
        raise ValueError('This pilot protocol specifies 50 initial reviews and 15 overlaps')
    groups = company_groups(dataset)
    pilot_names = {normalized_name(r.get('company_name') or r.get('company', '')) for r in pilot_records} - {''}
    pools = defaultdict(list)
    for g in groups:
        if not g['company_names'] or any(normalized_name(n) in pilot_names for n in g['company_names']):
            continue
        sec = [r for r in g['sources'] if r['source_kind'] == 'sec'
               and r.get('filing_retrieval_status') == 'retrieved'
               and r['eligibility']['reason'] == 'stage_and_insurance_use_case_unconfirmed']
        news = [r for r in g['sources'] if r['source_kind'] == 'news'
                and reviewable_news(r) and r['eligibility']['status'] != 'excluded']
        focus = [r for r in news if r.get('sampling_scope') == 'focus']
        controls = [r for r in news if r.get('sampling_scope') == 'control' and r['eligibility']['status'] == 'eligible']
        if sec: category = 'sec'
        elif focus: category = 'focus'
        elif controls: category = 'control'
        else: continue
        # Deterministic selection is separate from, and concealed from, human judgments.
        pools[category].append(g)
    quotas = {'sec':20, 'focus':20, 'control':10}
    selected = []
    selection = {}
    for category, quota in quotas.items():
        random.Random('company-pilot-20260928-' + category).shuffle(pools[category])
        take = pools[category][:quota]
        selected.extend(take)
        selection[category] = [g['review_id'] for g in take]
    if len(selected) != target:
        raise ValueError(f'Pilot source strata shortfall: { {k:len(v) for k,v in selection.items()} }')
    secondary = []
    for category, count in {'sec':6, 'focus':6, 'control':3}.items():
        ids = selection[category][:]
        random.Random('overlap-' + category).shuffle(ids)
        secondary.extend(ids[:count])
    by_id = {g['review_id']:g for g in selected}

    def packet(ids, reviewer):
        records = []
        for rid in ids:
            g = by_id[rid]
            # Never include search terms, strata, machine labels or automatic eligibility.
            evidence = []
            for r in g['sources']:
                item = {k:r.get(k) for k in ('id','company_name','source_url','published_date','title','publisher','stage')}
                item['source_kind'] = r['source_kind']
                if r['source_kind'] == 'sec':
                    item.update({k:r.get(k) for k in ('document_url','cik','form_type','filing_date','first_sale_date','industry_as_filed','offering_amount','amount_sold','remaining_amount','filing_retrieval_status','amendment')})
                    item['date_basis'] = 'SEC filing date, not a funding close date'
                else: item['date_basis'] = 'Indexed publication date, verify original source'
                evidence.append(item)
            records.append({'review_id':rid,'company':g['company'],'flags':g['flags'],'sources':evidence,
                            'relevance':None,'stage_eligibility':None,'recent_funding':None,
                            'reason':'','evidence_url':'','reviewer_name':'','reviewed_date':None})
        random.Random(reviewer + '-20260928').shuffle(records)
        return {'schema':'company-review-v1','dataset_id':dataset['dataset_id'],
                'dataset_sha256':fingerprint(dataset),'as_of':dataset['as_of'],
                'recency_days':thesis['recency_days'],'reviewer_id':reviewer,
                'purpose':'Initial rubric calibration; not final model ground truth', 'records':records}
    report = {'schema':'company-review-selection-v1','as_of':dataset['as_of'],
              'source_records':len(dataset['records']),'provisional_company_groups':len(groups),
              'source_composition':dict(Counter(r['source_kind'] for r in dataset['records'])),
              'mixed_source_groups':sum(len(g['source_kinds'])>1 for g in groups),
              'available_strata':{k:len(v) for k,v in pools.items()},'selected_strata':selection,
              'selected':target,'second_reviewer_overlap':overlap,'overlap_ids':secondary,
              'human_labels':0,'known_pilot_names_excluded':len(pilot_names),
              'policy':'All groupings provisional. No fuzzy automatic merge. 15 overlaps are an initial calibration subset, not a replacement for full pilot double labeling. All pilot company identities must be excluded from held-out testing.'}
    return groups, packet(list(by_id),'R1'), packet(secondary,'R2'), report
