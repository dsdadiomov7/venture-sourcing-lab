"""Evidence-first research ranking. Human judgments never enter public scoring."""
from __future__ import annotations

import math
import re
from urllib.parse import urlsplit


def public_input(row):
    """Explicit allowlist, including for calibration packets with reviewer prompts."""
    features = row.get('features', {})
    description = row.get('description', features.get('product_description', ''))
    url = row.get('description_source_url', row.get('description_url'))
    sourced = row.get('description_sourced', bool(row.get('description_source_url')))
    if not isinstance(description, str) or not isinstance(url, str):
        return None
    if not sourced or not description.strip() or urlsplit(url).scheme not in {'http', 'https'} or not urlsplit(url).netloc:
        return None
    return {'description': description.strip(), 'source_url': url,
            'industry': features.get('industry', '') if isinstance(features.get('industry', ''), str) else ''}


def evidence_hits(text, patterns):
    hits, negated = {}, []
    for key, pattern in patterns.items():
        found = []
        for match in re.finditer(pattern, text, flags=re.I):
            # Conservative local guard only; it is not a full negation parser.
            prefix = text[max(0, match.start()-45):match.start()]
            if re.search(r'\b(?:no|not|without|never)\b[^.;!?]{0,35}$', prefix, re.I):
                negated.append({'kind': key, 'term': match.group()})
                continue
            found.append({'term': match.group(), 'start': match.start(), 'end': match.end(),
                          'snippet': text[max(0, match.start()-45):min(len(text), match.end()+65)]})
        if found:
            hits[key] = found[:4]
    return hits, negated


def assess_capability(row, config):
    evidence = public_input(row)
    result = {'status': 'Insufficient evidence', 'lanes': [], 'source_url': None,
              'evidence': {}, 'limitations': [], 'reason': 'No usable sourced company description; enrich before ranking.'}
    if evidence is None:
        return result
    text = evidence['description']
    hits, negated = evidence_hits(text, config['patterns'])
    result.update(source_url=evidence['source_url'], evidence=hits)
    if negated:
        result['limitations'].append('Locally negated terms excluded; complex context still needs review.')
    has = lambda key: key in hits
    if has('benefits') and has('ai') and has('workflow') and not has('construction'):
        result.update(status='Direct workflow evidence', lanes=['employee_benefits_ai'],
                      reason='Description connects AI/automation with employee-benefits functionality.')
    elif has('construction') or (has('provider') and not has('benefits')):
        result.update(status='Adjacent market', reason='Description emphasizes a construction or provider/clinical workflow; insurer applicability needs separate evidence.')
    elif has('insurance') and has('workflow') and has('technology'):
        if has('pc'):
            result.update(status='Potential transfer' if has('life_health') else 'Adjacent market',
                          lanes=['insurance_back_office', 'related_insurtech'],
                          reason='Insurance workflow is described, but specialty/P&C or mixed-line applicability needs review.')
        else:
            result.update(status='Direct workflow evidence', lanes=['insurance_back_office', 'related_insurtech'],
                          reason='Description supports an insurance technology workflow; suitability for Unum remains unverified.')
    elif has('benefits') or (has('general_ops') and has('technology')):
        result.update(status='Potential transfer', lanes=['employee_benefits_ai'] if has('benefits') else ['insurance_back_office'],
                      reason='A benefits or enterprise operations capability is described; direct target application or AI use needs verification.')
    elif has('insurance'):
        result.update(status='Potential transfer', lanes=['related_insurtech'],
                      reason='Insurance activity is mentioned, but a relevant technology workflow is not yet established.')
    else:
        result.update(status='No supported match', reason='No target workflow is established by the available description. This is not a verified absence of capability.')
    result['limitations'].append('Screening rules are lexical and may miss synonyms or misunderstand context; no deployment or customer relationship inferred.')
    return result


def rank_public(rows, config, learned_scores=None):
    """Rank every row, with missing descriptions retained in the enrichment group."""
    learned_scores = learned_scores or {}
    seen, output = set(), []
    for row in rows:
        identity = row['review_id']
        if identity in seen:
            raise ValueError(f'Duplicate identity: {identity}')
        seen.add(identity)
        capability = assess_capability(row, config)
        score = learned_scores.get(identity) if public_input(row) else None
        if score is not None and (not isinstance(score, (int, float)) or not math.isfinite(score) or not 0 <= score <= 3):
            raise ValueError(f'Invalid learned score for {identity}')
        output.append({'review_id': identity, 'company': row['company'], 'capability': capability,
                       'legacy_model_score': score, 'financing_eligibility': 'Not assessed in this prototype'})
    priorities = {name: i for i, name in enumerate(config['ranking_order'])}
    output.sort(key=lambda r: (priorities[r['capability']['status']],
                              -(r['legacy_model_score'] if r['legacy_model_score'] is not None else -1),
                              r['review_id']))
    for i, row in enumerate(output, 1):
        row['public_rank'] = i
    return output


def attach_reviews(ranked, reviews):
    """No score/rank mutation: manual strategic fit is a separate output field."""
    index = {}
    allowed = {'High', 'Medium', 'Low', 'Unknown'}
    for row in reviews:
        identity = row['original_review_id']
        if identity in index or row['relevance'] not in allowed:
            raise ValueError('Duplicate or invalid reviewer judgment')
        index[identity] = row
    ids = {r['review_id'] for r in ranked}
    if set(index) - ids:
        raise ValueError('Review references a company absent from this ranking')
    output = []
    for row in ranked:
        review = index.get(row['review_id'])
        output.append({**row, 'unum_review': {
            'status': review['relevance'] if review else 'Not reviewed under v0.4',
            'reason_verbatim': review.get('reason_verbatim') if review else None,
            'origin': 'human_review' if review else None,
            'review_id': review['review_id'] if review else None,
            'internal_fit': 'See reviewer note; no separate component label collected' if review else 'Unknown',
        }})
    return output
