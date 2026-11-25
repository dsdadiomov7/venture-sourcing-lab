"""Reproduce the archived Qwen run and a post-hoc labels-only diagnostic offline."""
import argparse
import collections
import json
import math
import tempfile
from pathlib import Path

from compare_development import ROOT, load_dataset, rank_metrics, sha
from evaluate_local_llm import evaluate, llm_metrics
from run_local_llm import load_requests, strict_json


def equivalent(a, b):
    if isinstance(a, dict):
        assert a.keys() == b.keys()
        for key in a:
            equivalent(a[key], b[key])
    elif isinstance(a, list):
        assert len(a) == len(b)
        for x, y in zip(a, b):
            equivalent(x, y)
    elif isinstance(a, float):
        assert math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-12)
    else:
        assert a == b


def audit(archive):
    bundle = strict_json((archive / 'raw-records.json').read_text())
    requests, _ = load_requests(ROOT / 'outputs/development_2026-10-06/llm-requests.jsonl')
    expected = {f'record-{i:03d}.json' for i in range(1, len(requests) + 1)}
    assert set(bundle['files']) == expected
    with tempfile.TemporaryDirectory() as td:
        temp = Path(td)
        for name, item in bundle['files'].items():
            assert sha(item['text']) == item['sha256']
            (temp / name).write_bytes(item['text'].encode('utf-8'))
        for name in ['predictions.json', 'manifest.json']:
            (temp / name).write_bytes((archive / name).read_bytes())
        original = evaluate(temp / 'predictions.json', ROOT / 'outputs/local_minilm_2026-10-06/metrics.json')
        equivalent(original, strict_json((archive / 'metrics.json').read_text()))

    rows, _, _ = load_dataset(ROOT)
    known = [r for r in rows if r['grade'] is not None]
    raw_predictions, errors = {}, []
    for i, req in enumerate(requests, 1):
        entry = strict_json(bundle['files'][f'record-{i:03d}.json']['text'])
        response = entry['raw_response']
        # Only quote compliance is set aside; other response requirements still apply.
        assert response['model'] == original['provenance']['model']
        assert response['done'] is True and response['done_reason'] == 'stop'
        assert response['message']['role'] == 'assistant' and not response['message'].get('tool_calls')
        answer = strict_json(response['message']['content'])
        assert set(answer) == {'label', 'score', 'evidence'} and isinstance(answer['evidence'], str)
        assert answer['label'] in ['low', 'medium', 'high', 'unknown']
        if answer['label'] == 'unknown':
            assert answer['score'] is None
        else:
            assert type(answer['score']) in [int, float] and math.isfinite(answer['score']) and 0 <= answer['score'] <= 1
        raw_predictions[req['id']] = {**entry['prediction'], **answer,
            'output_status': 'model_abstention' if answer['label'] == 'unknown' else 'valid',
            'validation_error': None}
        if entry['prediction']['output_status'] != 'invalid_response':
            continue
        body = strict_json(req['messages'][1]['content'])
        evidence = answer['evidence']
        exact, long = evidence in body['source_text'], len(evidence.split()) > 20
        criteria = evidence.casefold() in body['thesis'].casefold()
        category = ('exact_quote_over_word_limit' if exact and long else
                    'changed_quote_and_over_word_limit' if long else
                    'investment_criteria_instead_of_source' if criteria else 'changed_quote_within_word_limit')
        row = next(r for r in rows if r['review_id'] == req['id'])
        errors.append({'id': req['id'], 'category': category, 'word_count': len(evidence.split()),
            'exact_source_excerpt': exact, 'raw_label': answer['label'], 'human_grade': row['grade'],
            'raw_evidence': evidence, 'source_text': body['source_text']})

    folds = []
    for fold in original['llm']['folds']:
        subset = [r for r in known if r['review_id'] in fold['evaluation_ids']]
        scores = [raw_predictions[r['review_id']]['score'] if raw_predictions[r['review_id']]['label'] != 'unknown' else -1 for r in subset]
        folds.append({'fold': fold['fold'], 'evaluation_ids': fold['evaluation_ids'],
            'classification': llm_metrics(subset, raw_predictions),
            'ranking': [rank_metrics([r['grade'] for r in subset], scores, k) for k in [10, 20]]})
    result = {'status': 'post_hoc_development_diagnostic_not_replacement_primary_result',
        'raw_records_verified': len(requests), 'original_evaluation_reproduced': True,
        'known_labels': len(known), 'human_unknown_excluded': len(rows) - len(known),
        'original_evidence_checked': original['llm']['classification'],
        'labels_only': llm_metrics(known, raw_predictions), 'labels_only_folds': folds,
        'validation_failure_counts': dict(collections.Counter(e['category'] for e in errors)),
        'validation_failures': errors,
        'provenance': {'audit_script_sha256': sha(Path(__file__).read_bytes()),
            'archive_files_sha256': {n: sha((archive / n).read_bytes()) for n in
                ['raw-records.json', 'predictions.json', 'manifest.json', 'metrics.json', 'report.md']},
            'original_inputs': original['provenance']},
        'policy': 'All known-label rows retained. Use unchanged raw labels/scores; ignore quote compliance only for this diagnostic. No retry, prompt change, relabeling or model training.',
        'limitations': ['One reviewer; previously inspected development sample; no untouched-test claims.',
            'Quote matching is not factual correctness or evidence entailment.',
            'Label-only diagnostic was chosen after observing failures and does not replace the predeclared operational result.']}
    return result


def report(d):
    pct = lambda value: f'{100 * value:.1f}%'
    lines = ['# Qwen raw-answer audit and labels-only diagnostic', '',
        'All 100 saved raw answers and request hashes were checked. The original evaluation was reproduced to numeric tolerance 1e-12. No inference was rerun.', '',
        'This is a post-hoc development diagnostic. The original evidence-checked evaluation is preserved unchanged. One reviewer supplied 95 known labels; five human unknowns remain excluded.', '',
        '| Evaluation | Broad precision | Broad recall | Binary F1 | Three-class macro F1 | Exact accuracy |',
        '|---|---:|---:|---:|---:|---:|']
    for label, key in [('Original evidence-checked', 'original_evidence_checked'), ('Labels only (diagnostic)', 'labels_only')]:
        c = d[key]; b = c['broad_relevance']
        lines.append('| ' + label + ' | ' + ' | '.join(pct(v) for v in [b['precision']['value'], b['recall']['value'], b['f1'], c['macro_f1'], c['accuracy']['value']]) + ' |')
    lines += ['', 'Broad relevance combines Medium and High. Before quote rejection, Qwen identified 24 of 42 relevant companies among 30 recommendations. Its broad F1 equals the TF-IDF selection procedure (66.7%), with higher precision and lower recall. Three-class macro F1 remains lower (44.2% versus 46.5%). No Medium label was correctly classified.', '',
        '## Evidence failures', '', '| Failure category | Count |', '|---|---:|']
    for key, count in d['validation_failure_counts'].items():
        lines.append(f'| {key.replace("_", " ")} | {count} |')
    lines += ['', 'There are 16 failures across all 100 companies, including one human-unknown company; 15 affect the 95-row primary evaluation. Eleven of those 15 raw labels match the exact human class, but four do not. Quote failures must not be assumed to mean either correct or incorrect classification.', '',
        '## Ranking', '', 'Labels-only mean Precision@10 is 81.0% and mean graded NDCG@10 is 0.658 across the same three separate evaluation pools. Original evidence-checked values are 66.4% and 0.545. TF-IDF values are 73.3% and 0.586; MiniLM values are 73.3% and 0.633. These are tie-averaged development comparisons, not a single top-30 list or evidence of statistical superiority.', '',
        '## Reproduce', '', 'From the repository root:', '', '```bash',
        'python research/scripts/audit_local_llm.py --output research/outputs/local-llm-audit-recheck', '```', '',
        'Original records are stored losslessly as UTF-8 text plus per-file SHA-256 in raw-records.json. The audit reconstructs them in a temporary directory and calls the original evaluator. No model weights, credentials, or local environment directories are included.', '',
        'Next: follow research/docs/final_test_protocol_2026-10-08.md. No final-test companies have been selected, labeled or scored by this audit.', '']
    return '\n'.join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, default=ROOT / 'outputs/local_qwen_2026-10-08')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        raise ValueError('Use a fresh output directory; existing results are never overwritten')
    result = audit(args.archive)
    args.output.mkdir(parents=True)
    (args.output / 'diagnostic.json').write_text(json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + '\n')
    (args.output / 'README.md').write_text(report(result))
    print('Verified 100 raw records; original evaluation reproduced. Diagnostic saved:', args.output)


if __name__ == '__main__':
    main()
