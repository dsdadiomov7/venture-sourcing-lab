#!/usr/bin/env python3
"""Import the returned v0.4 review without changing prior labels or frozen inputs."""
import argparse
from collections import Counter
from datetime import date, datetime
import hashlib
import json
from pathlib import Path
from openpyxl import load_workbook


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def json_value(value):
    return value.isoformat() if isinstance(value, (date, datetime)) else value


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--review', type=Path, required=True)
    parser.add_argument('--original', type=Path, required=True)
    parser.add_argument('--packet', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    packet = json.loads(args.packet.read_text())
    returned = load_workbook(args.review, data_only=False)
    original = load_workbook(args.original, data_only=False)
    if returned.sheetnames != original.sheetnames:
        raise ValueError('Worksheet names differ from the supplied template')
    rows = packet['records']
    expected = {row['review_id']: row for row in rows}
    sheet = returned['Review']
    labels, seen = [], set()
    for row_number in range(9, 9 + len(rows)):
        values = [sheet.cell(row_number, col).value for col in range(1, 11)]
        review_id, company, _, _, rating, reason, _, _, _, old_id = values
        if review_id not in expected or review_id in seen:
            raise ValueError(f'Unknown or duplicate review ID: {review_id}')
        row = expected[review_id]
        if company != row['company'] or old_id != row['original_review_id']:
            raise ValueError(f'Company identity changed: {review_id}')
        if rating not in {'High', 'Medium', 'Low', 'Unknown'}:
            raise ValueError(f'Missing or invalid rating: {review_id}')
        if reason is not None and not isinstance(reason, str):
            raise ValueError(f'Non-text reason: {review_id}')
        if sheet.cell(row_number, 6).data_type == 'f':
            raise ValueError(f'Reason must be literal text: {review_id}')
        seen.add(review_id)
        labels.append({'review_id': review_id, 'original_review_id': old_id,
                       'company': company, 'relevance': rating,
                       'reason_verbatim': reason})
    changes = []
    for source in original:
        target = returned[source.title]
        for row in range(1, max(source.max_row, target.max_row) + 1):
            for col in range(1, max(source.max_column, target.max_column) + 1):
                if source.title == 'Review' and 9 <= row < 9 + len(rows) and col in (5, 6):
                    continue
                before, after = source.cell(row, col), target.cell(row, col)
                if before.value != after.value:
                    changes.append({'sheet': source.title, 'cell': before.coordinate,
                                    'before': json_value(before.value), 'after': json_value(after.value)})
    if changes:
        raise ValueError('Non-review content changed; inspect before importing: ' + json.dumps(changes))
    hashes = {name: digest(path) for name, path in
              [('returned_workbook', args.review), ('original_workbook', args.original), ('review_packet', args.packet)]}
    result = {'version': 'unum-calibration-labels-2026-10-13-v1',
              'rubric_version': packet['rubric_version'],
              'role': 'development_only_purposive_recalibration',
              'reviewer_count': 1, 'previous_labels_modified': False,
              'reason_policy': 'Verbatim reviewer judgments; may contain private organizational context not available in public model inputs.',
              'input_sha256': hashes, 'counts': dict(Counter(x['relevance'] for x in labels)),
              'records': labels}
    audit = {'input_sha256': hashes, 'record_count': len(labels), 'unique_ids': len(seen),
             'valid_ratings': len(labels), 'nonempty_reasons': sum(bool(x['reason_verbatim']) for x in labels),
             'non_review_value_or_formula_changes': changes,
             'comparison_scope': 'Cell values and formulas, including added cells; formatting and cached formula results not compared.',
             'raw_labels_and_notes_preserved': True,
             'model_training_performed': False, 'performance_evaluation_performed': False,
             'limitations': ['Purposively selected previously reviewed companies.',
                            'Descriptions refreshed and analyst use-case prompts supplied.',
                            'One reviewer; labels can reflect private context absent from public descriptions.',
                            'Not a held-out performance test; do not compute generalization claims from this batch.']}
    args.out.mkdir(parents=True, exist_ok=True)
    for filename, value in [('labels.json', result), ('review-audit.json', audit)]:
        target = args.out / filename
        content = json.dumps(value, ensure_ascii=False, indent=2) + '\n'
        if target.exists() and target.read_text() != content:
            raise ValueError(f'Refusing to overwrite a different import: {target}')
        target.write_text(content)
    print(json.dumps({'counts': result['counts'], 'non_review_changes': len(changes), 'records': len(labels)}))


if __name__ == '__main__':
    main()
