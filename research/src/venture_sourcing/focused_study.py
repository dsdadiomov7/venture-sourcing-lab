"""Scope gates and review preparation. Discovery scores are never human labels."""
from __future__ import annotations
import hashlib
import json
import random
import re
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlparse
from .baseline import score_record
from .annotation import DIMENSIONS
from .normalize import normalize_company_name

LABELS = ('low', 'medium', 'high')

def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

def text_hash(text):
    return hashlib.sha256(text.encode()).hexdigest()

def stage(value):
    value = str(value or '').lower().replace('–', '-').replace('—', '-')
    m = re.search(r'\bseries\s+([a-z])\b', value)
    if m: return f'series {m[1]}'
    if re.search(r'\bpre[- ]?seed\b', value): return 'pre-seed'
    if re.search(r'\bseed\b', value): return 'seed'
    return 'unknown'

def eligibility(row, thesis, as_of):
    end = date.fromisoformat(as_of)
    start = end - timedelta(days=int(thesis['recency_days']) - 1)
    try: published = date.fromisoformat(row.get('published_date', ''))
    except ValueError: return {'status': 'review', 'reason': 'missing_or_invalid_date'}
    if published > end: return {'status': 'excluded', 'reason': 'future_announcement'}
    if published < start: return {'status': 'excluded', 'reason': 'outside_recent_window'}
    if re.search(r'\b(debt|credit facility|loan|ipo|initial public offering|public offering|fund [ivx]+|fund closing)\b', row.get('title', ''), re.I):
        return {'status': 'excluded', 'reason': 'ineligible_transaction'}
    funding_stage = stage(row.get('stage') or row.get('title'))
    if funding_stage == 'unknown': return {'status': 'review', 'reason': 'unknown_stage'}
    if funding_stage not in thesis['preferred_stages']: return {'status': 'excluded', 'reason': 'stage_later_than_series_b'}
    if row.get('kind') == 'sec_filing':
        # Filing date, securities sold and an extracted stage are not proof of a new round.
        evidence = row.get('funding_verification') or {}
        try:
            funding_date = date.fromisoformat(evidence.get('funding_date',''))
            evidence_date = date.fromisoformat(evidence.get('source_published_date',''))
        except (TypeError, ValueError): return {'status':'review','reason':'sec_new_round_evidence_required'}
        source = urlparse(evidence.get('source_url',''))
        if (row.get('amendment') or row.get('pooled_fund') is True or row.get('business_combination') is True
            or row.get('debt') is True and row.get('equity') is not True
            or row.get('funding_event_verified') is not True or evidence.get('verified') is not True
            or evidence_date > end
            or not evidence.get('reviewer_id') or not evidence.get('evidence')
            or stage(evidence.get('stage')) != funding_stage or source.scheme!='https' or not source.hostname):
            return {'status':'review','reason':'sec_new_round_evidence_required'}
        if not start <= funding_date <= end: return {'status':'excluded','reason':'verified_funding_outside_window'}
        return {'status':'eligible','reason':'human_verified_sec_linked_new_round'}
    if row.get('kind') == 'pilot' or row.get('amendment'):
        return {'status': 'review', 'reason': 'not_a_confirmed_new_round_announcement'}
    return {'status': 'eligible', 'reason': 'date_and_disclosed_stage_pass_subject_to_source_review'}

def prepare(dataset, thesis, as_of, output):
    output = Path(output); output.mkdir(parents=True, exist_ok=False)
    rows, seen = [], set()
    for item in dataset['records']:
        if item['id'] in seen: raise ValueError('Duplicate record ID')
        seen.add(item['id'])
        r = dict(item); r['eligibility'] = eligibility(r, thesis, as_of)
        # Candidate generation only: do not use assistant summaries or invented business descriptions.
        scored = score_record({'title': r['title'], 'raw_text': '', 'stage_normalized': stage(r.get('stage') or r['title'])}, thesis)
        r['discovery_score'] = scored['baseline_score']; r['discovery_evidence'] = scored['baseline_evidence']
        rows.append(r)
    rows.sort(key=lambda r: (-r['discovery_score'], r['id']))
    payload = {**dataset, 'records': rows, 'as_of': as_of, 'thesis_version': thesis['version']}
    (output/'discovery.json').write_text(json.dumps(payload,indent=2)+'\n')
    source_hash = fingerprint(dataset)
    candidates = [r for r in rows if r['eligibility']['status'] != 'excluded']
    rng = random.Random(20260927)
    focus = [r for r in candidates if 'insurance_focus' in r.get('discovery_queries', [])]
    controls = [r for r in candidates if r not in focus]
    rng.shuffle(focus); rng.shuffle(controls)
    review_rows = focus[:24] + controls[:24]
    leftovers = [r for r in candidates if r not in review_rows]; rng.shuffle(leftovers)
    review_rows += leftovers[:max(0,48-len(review_rows))]
    sample_ids = {r['id'] for r in review_rows}
    for reviewer in ('R1', 'R2'):
        # Include controls, not only positive keyword hits; no predictions/sampling tags in packets.
        packet = [{'id':r['id'], 'record_id':r['id'], 'company':r.get('company_name','') or 'Company name needs verification', 'source_url':r['source_url'],
            'published_date':r['published_date'], 'publication_date':r['published_date'], 'related_sources':[],
            'dimension_scores':{d:None for d in DIMENSIONS}, 'uncertainty_flag':False, 'metadata_correction':'',
            'source_verified':False, 'verified_stage':None,
            'eligibility_decision':None, 'relevance_label':None, 'evidence':'', 'rationale':'',
            'review_status':'pending', 'reviewed_at':None} for r in review_rows]
        random.Random(reviewer).shuffle(packet)
        payload = {'schema_version':1,'dataset_id':dataset.get('dataset_id','focused-discovery'),'dataset_sha256':source_hash,
            'reviewer_id':reviewer,'rubric_version':thesis['version'],'thesis_version':thesis['version'],
            'phase':'focused_rubric_calibration','records':packet}
        (output/f'reviewer_{reviewer}.json').write_text(json.dumps(payload,indent=2)+'\n')
        template = Path(__file__).resolve().parents[2]/'templates/focused_reviewer.html'
        safe = json.dumps(payload).replace('<', chr(92)+'u003c').replace('&', chr(92)+'u0026')
        (output/f'reviewer_{reviewer}.html').write_text(template.read_text().replace('__PACKET_JSON__',safe))
    summary = {'as_of':as_of,'thesis_version':thesis['version'],'records':len(rows),
        'eligible_stage_date_candidates':sum(r['eligibility']['status']=='eligible' for r in rows),
        'review_queue':sum(r['eligibility']['status']=='review' for r in rows),
        'excluded':sum(r['eligibility']['status']=='excluded' for r in rows),
        'title_keyword_hits':sum(r['discovery_score']>0 for r in rows),
        'review_sample_records':len(review_rows),'human_labels':0,'model_metrics':None,
        'note':'Headline-only discovery, not a verified shortlist or model evaluation. Review original sources; collect permitted original text before training.'}
    (output/'readiness.json').write_text(json.dumps(summary,indent=2)+'\n')
    # Draft only. Human-resolved company groups and a frozen manifest are required for evaluation.
    manifest = {'dataset_sha256':source_hash,'frozen_at':None,'assignments':[
        {'id':r['id'],'company_group':normalize_company_name(r.get('company_name','')) or None,'partition':'pilot' if r['id'] in sample_ids else 'unassigned'} for r in rows]}
    (output/'split_manifest.draft.json').write_text(json.dumps(manifest,indent=2)+'\n')
    (output/'pilot_registry.json').write_text(json.dumps({'dataset_sha256':source_hash,'records':[
        {'id':r['id'],'source_url':r['source_url'],'company_name':r.get('company_name',''),'identity_verified':False} for r in review_rows]},indent=2)+'\n')
    return summary
