"""Validate the fixed evidence snapshot and export label-free model inputs.

Does not fit models, read ratings, or modify prior research files.
"""
import argparse
import hashlib
import json
from pathlib import Path

FIELDS = ('customer', 'product', 'workflow', 'inputs', 'outputs', 'market')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--directory', type=Path, required=True)
    args = parser.parse_args()
    folder = args.directory
    source = folder / 'evidence.json'
    snapshot = json.loads(source.read_text())
    records = snapshot['records']
    assert len(records) == 80
    assert len({r['review_id'] for r in records}) == 80
    assert len({r['group_id'] for r in records}) == 80
    exported = []
    for record in records:
        fields = record['fields']
        assert tuple(fields) == FIELDS
        assert all(value is None or isinstance(value, str) and value.strip() for value in fields.values())
        assert all(fields[key] for key in ('customer', 'product', 'workflow', 'market'))
        assert record['missing_fields'] == [key for key in FIELDS if fields[key] is None]
        assert any(s['status'] == 'retrieved' and s['url'].startswith('https://') for s in record['sources'])
        text = '\n'.join(f'{key.title()}: {fields[key]}.' for key in FIELDS if fields[key] is not None)
        exported.append({'review_id': record['review_id'], 'group_id': record['group_id'],
                         'text': text, 'text_sha256': hashlib.sha256(text.encode()).hexdigest()})
    summary = {
        'records': len(records),
        'records_with_retrieved_primary_sources': sum(any(s['status'] == 'retrieved' for s in r['sources']) for r in records),
        'complete_six_field_records': sum(not r['missing_fields'] for r in records),
        'missing_fields': {r['review_id']: r['missing_fields'] for r in records if r['missing_fields']},
        'label_scope_review_required': [r['review_id'] for r in records if r['label_review_required']],
        'evidence_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
        'feature_fields_allowlist': list(FIELDS),
        'ratings_read_or_modified': False,
        'reviewer_notes_in_features': False,
        'company_names_as_feature_fields': False,
        'unum_hypotheses_in_features': False,
        'model_trained': False,
        'historical_tests_modified': False,
        'independently_blinded_extraction': False,
        'funding_eligibility_verified': False,
        'ready_for_planned_model_comparison': False,
        'reason': 'Akur8 current life-insurance capability expands the previous P&C-only description; preserve labels pending focused review. Remaining nulls are explicitly unknown, not negative evidence.'
    }
    report = ['# Evidence source review — November 16, 2026', '',
              'All 80 existing development companies received a current primary-source review. This verifies what their linked websites describe; it does not independently validate product performance or re-establish every SEC issuer identity.', '',
              f"{summary['complete_six_field_records']} records have all six descriptive fields. Four retain explicit unknowns. No ratings were changed and no model was retrained.", '',
              '## One targeted rating-scope check', '',
              'Akur8 was previously described as P&C pricing and reserving software. Its current site also describes life-insurance and pension actuarial modeling. The old ratings remain authoritative until reviewed against this broader evidence. This is an evidence-scope flag, not a recommendation to raise the rating.', '',
              '## Interpretation', '',
              'These are paraphrased vendor claims. A vendor case study is identified as such; it is not independent validation. Missing fields mean not established in the inspected sources. Possible Unum applications and deployment assumptions are excluded from model text. The assistant had historical project context, so this is not a blinded extraction study.', '',
              'Funding stage, financing recency, operating-company eligibility and relevance are separate questions. This refresh changes none of the funding filters or SEC amount interpretations. Historical test sets remain unavailable for training.', '',
              '## Files', '',
              '- evidence.json: sourced field-level descriptions, missing fields, and scope flags.',
              '- model-inputs.json: deterministic export of the six allowed descriptive fields only, with IDs and hashes.',
              '- protocol.json: extraction rules and limitations.',
              '- validation.json: coverage, checks and comparison gate.',
              '- use-case-brief.md: user-defined research scope; not a vendor claim or per-company feature.', '',
              'The prior v2 targets.json remains the label source. This snapshot deliberately does not duplicate or rewrite ratings.', '',
              '## Company evidence register', '',
              '| ID | Company | Documented market | Missing fields | Primary sources |',
              '|---|---|---|---|---|']
    for r in records:
        links = ' · '.join(f'[Source {i+1}]({s["url"]})' for i, s in enumerate(s for s in r['sources'] if s['status'] == 'retrieved'))
        report.append(f"| {r['review_id']} | {r['company']} | {r['fields']['market']} | {', '.join(r['missing_fields']) or 'None'} | {links} |")
    report += ['', '## Next experiment', '',
               'After the evidence-scope decision is recorded, compare the refreshed representation with the prior representation using the same companies, group assignments, folds, learner settings and evaluation definitions. Fit vectorizers inside training folds. Report macro-F1, precision, recall, Precision@10 and NDCG@10, including fold variability. Treat this as adaptive development analysis, not a new independent test. A future generalization claim needs a separate untouched company set.', '',
               'The single reviewer provides both capability and priority judgments. Keep those targets separate; Unknown and missing priority labels must not be replaced by capability labels.', '']
    outputs = {'model-inputs.json': json.dumps({'version': 'evidence80-v3', 'records': exported}, indent=2) + '\n',
               'validation.json': json.dumps(summary, indent=2) + '\n', 'README.md': '\n'.join(report)}
    for name, content in outputs.items():
        path = folder / name
        if path.exists():
            assert path.read_text() == content, f'Refusing to overwrite differing file: {path}'
    for name, content in outputs.items():
        (folder / name).write_text(content)
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
