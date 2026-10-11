"""Read a returned workbook without editing it; preserve labels and review deviations."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

import openpyxl

LABELS = ('Low', 'Medium', 'High', 'Unknown')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def comparable(value):
    if not isinstance(value, str):
        return value
    # Some spreadsheet clients wrap long URL literals on save. Preserve raw
    # formulas in the audit; only classify this exact wrapper as equivalent.
    literal = r'"(?:[^"]|"")*"'
    pattern = r'_xlfn\._LONGTEXT\((' + literal + r'(?:,' + literal + r')*)\)'
    def joined(match):
        parts = re.findall(literal, match.group(1))
        return '"' + ''.join(p[1:-1] for p in parts) + '"'
    return re.sub(pattern, joined, value).strip()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workbook', type=Path, required=True)
    parser.add_argument('--original', type=Path, required=True)
    parser.add_argument('--packet', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--library-file-id', required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError('Output already exists; preserve the first imported review')
    packet = json.loads(args.packet.read_text())
    expected = {r['review_id']: r for r in packet['records']}
    returned = openpyxl.load_workbook(args.workbook, data_only=False)
    original = openpyxl.load_workbook(args.original, data_only=False)
    if returned['Guide']['B26'].value != digest(args.packet):
        raise ValueError('Returned workbook packet identity mismatch')
    if returned.sheetnames != original.sheetnames:
        raise ValueError('Workbook sheets changed')
    if [c.value for c in returned['Review'][7]] != [c.value for c in original['Review'][7]]:
        raise ValueError('Review columns changed')
    records, notes, seen = [], [], set()
    strata = defaultdict(Counter)
    for row in returned['Review'].iter_rows(min_row=8, max_row=returned['Review'].max_row, values_only=True):
        if not row[0]:
            continue
        rid, company, label = row[:3]
        if rid in seen or rid not in expected or company != expected[rid]['company'] or label not in LABELS:
            raise ValueError(f'Invalid or changed review identity/label: {rid}')
        seen.add(rid)
        records.append({'review_id': rid, 'company': company, 'relevance': label})
        notes.append({'review_id': rid, 'notes': row[4], 'funding_eligibility_as_reviewed': row[6]})
        strata[expected[rid]['source_group']][label] += 1
    if seen != set(expected):
        raise ValueError('Missing review records')
    changes = []
    for name in original.sheetnames:
        sheet = returned[name]
        for row in sheet.iter_rows():
            for cell in row:
                before = original[name][cell.coordinate].value
                if before == cell.value:
                    continue
                if name == 'Review' and cell.column in (3, 5, 7) and cell.row >= 8:
                    continue
                if name == 'Guide' and cell.coordinate == 'B25':
                    continue
                changes.append({'sheet': name, 'cell': cell.coordinate,
                                'original': before, 'returned': cell.value,
                                'equivalent_after_formula_wrapper_and_whitespace_normalization': comparable(before) == comparable(cell.value)})
    label_counts = Counter(r['relevance'] for r in records)
    labels = {'packet_sha256': digest(args.packet), 'records': records}
    audit = {
        'imported_at_utc': datetime.now(timezone.utc).isoformat(),
        'workbook_library_file_id': args.library_file_id,
        'workbook_sha256': digest(args.workbook),
        'original_workbook_sha256': digest(args.original),
        'packet_sha256': digest(args.packet),
        'labels_as_returned': True, 'reviewer_count': 1,
        'model_inputs_changed': False, 'model_predictions_evaluated': False,
        'reviewed_count': len(records), 'label_counts': dict(label_counts),
        'source_stratum_counts': {k: dict(v) for k, v in strata.items()},
        'funding_counts_as_reviewed': dict(Counter(r['funding_eligibility_as_reviewed'] for r in notes)),
        'review_minutes_as_reported': returned['Guide']['B25'].value,
        'reviewer_notes': notes, 'changes_outside_review_inputs': changes,
        'limitations': [
            'Source-balanced broad-pool sample, not a model-ranked shortlist or natural market sample.',
            'Only one High label; recall for that class will be extremely unstable.',
            'Reviewer supplied external evidence and changed some source fields; inference must retain the original frozen text.',
            'Funding judgments are reviewer annotations, not independently verified financing facts.',
            'No second reviewer or inter-reviewer agreement measurement.',
            'Do not train or tune on these labels while calling this an untouched final test.'
        ]
    }
    args.output.mkdir(parents=True)
    for filename, data in [('labels.json', labels), ('review-audit.json', audit)]:
        (args.output / filename).write_text(json.dumps(data, indent=2, ensure_ascii=False, default=str) + '\n')
    print(json.dumps({'reviewed': len(records), 'labels': dict(label_counts), 'substantive_source_changes': sum(not c['equivalent_after_formula_wrapper_and_whitespace_normalization'] for c in changes), 'labels_sha256': digest(args.output/'labels.json')}))


if __name__ == '__main__':
    main()
