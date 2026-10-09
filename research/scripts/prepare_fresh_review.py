#!/usr/bin/env python3
"""Reproduce identity reconciliation and source-stratified sampling, without labels."""
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compare_development import legal_name

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'outputs/final_review_2026-10-09'

def main():
    frame = json.loads((OUT / 'initial-frame.json').read_text())
    decisions = json.loads((OUT / 'identity-decisions.json').read_text())
    registry = json.loads((ROOT / 'outputs/final_test_boundary_2026-10-06/registry.json').read_text())
    names = {legal_name(r['company']) for r in registry['records'] if r['company']}
    mapping = {alias: canonical for canonical, aliases in decisions['canonical_groups'].items() for alias in aliases}
    groups = {}
    exclusions = list(frame['exclusions'])
    for row in frame['records']:
        canonical = mapping.get(row['company'], row['company'])
        if row['company'] in decisions['exclude_groups']:
            exclusions.append({'company': row['company'], 'reason': decisions['exclude_groups'][row['company']]})
            continue
        if legal_name(canonical) in names:
            exclusions.append({'company': row['company'], 'canonical_company': canonical, 'reason': 'prior exposure after alias reconciliation'})
            continue
        groups.setdefault(legal_name(canonical), []).append((canonical, row))
    reconciled = []
    for key, members in groups.items():
        rows = [r for _, r in members]
        sid = min(r['stable_company_id'] for r in rows)
        records = {r['id']: r for m in rows for r in m['records']}
        reconciled.append({
            'stable_company_id': sid, 'company': members[0][0],
            'aliases': sorted({r['company'] for r in rows}),
            'source_group': 'SEC-containing' if any(r['source_group']=='SEC-containing' for r in rows) else 'news-only',
            'source_urls': sorted({u for r in rows for u in r['source_urls']}),
            'records': list(records.values()),
            'order': hashlib.sha256(('20261008|' + sid).encode()).hexdigest(),
        })
    reconciled.sort(key=lambda r: (r['source_group'], r['order']))
    selected = []
    for stratum in ['SEC-containing', 'news-only']:
        selected += [r for r in reconciled if r['source_group'] == stratum][:25]
    selected.sort(key=lambda r: r['order'])
    for i, row in enumerate(selected, 1):
        row['review_id'] = f'F1-{i:03d}'
    result = {'snapshot_generated_at': frame['snapshot_generated_at'], 'window':frame['window'],
              'identity_decisions_sha256': hashlib.sha256((OUT/'identity-decisions.json').read_bytes()).hexdigest(),
              'candidate_counts': {s:sum(r['source_group']==s for r in reconciled) for s in ['SEC-containing','news-only']},
              'records':selected, 'exclusions':exclusions, 'reconciled_candidates':reconciled}
    (OUT/'selection.json').write_text(json.dumps(result, ensure_ascii=False, separators=(',', ':'))+'\n')
    print(json.dumps({'candidate_counts':result['candidate_counts'], 'selected':len(selected)}))
    for r in selected:
        print(r['review_id'], r['source_group'], r['company'])

if __name__ == '__main__':
    main()
