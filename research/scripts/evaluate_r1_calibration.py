"""Reproduce the initial single-reviewer keyword diagnostic; no model fitting."""
import argparse
import collections
import hashlib
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from venture_sourcing.baseline import score_record
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support
import sklearn


def binary_metrics(truth, predictions):
    p, r, f, _ = precision_recall_fscore_support(truth, predictions, average='binary', zero_division=0)
    return {'precision': float(p), 'recall': float(r), 'f1': float(f),
            'confusion_matrix_tn_fp_fn_tp': confusion_matrix(truth, predictions, labels=[False, True]).ravel().tolist()}


def ranking_metrics(rows, k):
    k = min(k, len(rows))
    top = rows[:k]
    grades = [r['human_grade'] for r in rows]
    dcg = sum((2 ** r['human_grade'] - 1) / math.log2(i + 2) for i, r in enumerate(top))
    ideal = sum((2 ** g - 1) / math.log2(i + 2) for i, g in enumerate(sorted(grades, reverse=True)[:k]))
    # Average over all permutations inside equal-score groups; lexical ID order is arbitrary.
    expected_high, expected_broad, expected_dcg, position = 0, 0, 0, 0
    for score in sorted({r['score'] for r in rows}, reverse=True):
        group = [r for r in rows if r['score'] == score]
        slots = range(position, min(position + len(group), k))
        mean_high = sum(r['human_grade'] == 2 for r in group) / len(group)
        mean_broad = sum(r['human_grade'] > 0 for r in group) / len(group)
        mean_gain = sum(2 ** r['human_grade'] - 1 for r in group) / len(group)
        for i in slots:
            expected_high += mean_high
            expected_broad += mean_broad
            expected_dcg += mean_gain / math.log2(i + 2)
        position += len(group)
    high = sum(g == 2 for g in grades)
    broad = sum(g > 0 for g in grades)
    return {'k': k,
            'high_precision': sum(r['human_grade'] == 2 for r in top) / k,
            'high_recall': sum(r['human_grade'] == 2 for r in top) / high if high else 0,
            'broad_precision': sum(r['human_grade'] > 0 for r in top) / k,
            'broad_recall': sum(r['human_grade'] > 0 for r in top) / broad if broad else 0,
            'ndcg_exponential_gain': dcg / ideal if ideal else 0,
            'tie_averaged_high_precision': expected_high / k,
            'tie_averaged_high_recall': expected_high / high if high else 0,
            'tie_averaged_broad_precision': expected_broad / k,
            'tie_averaged_broad_recall': expected_broad / broad if broad else 0,
            'tie_averaged_ndcg_exponential_gain': expected_dcg / ideal if ideal else 0}


def evaluate(dataset, thesis, descriptions=None):
    records = dataset['records']
    ids = [r['review_id'] for r in records]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate company review IDs')
    scored = []
    for row in records:
        # Optional descriptions are a separately frozen, source-attributed input.
        # Human labels, notes, identity notes and quality flags are never features.
        evidence = [e['values_as_supplied'] for e in row['evidence']]
        titles = sorted({e.get('Headline / SEC notice', '') for e in evidence} - {''})
        industries = sorted({e.get('SEC industry', '') for e in evidence} - {''})
        features = {'title': '\n'.join(titles), 'industry': '\n'.join(industries), 'stage_normalized': 'unknown'}
        if descriptions is not None:
            features['product_description'] = descriptions.get(row['review_id'], '')
        result = score_record(features, thesis)
        scored.append({'review_id': row['review_id'], 'company': row['company_as_supplied'],
                       'human_grade': row['relevance_grade'], 'human_label': row['labels_original']['strategic_relevance'],
                       'predicted_label': result['baseline_label'], 'score': result['baseline_score'],
                       'keyword_evidence': result['baseline_evidence'], 'features': features,
                       'source_types': sorted({e['Source type'] for e in evidence})})
    evaluated = sorted((r for r in scored if r['human_grade'] is not None), key=lambda r: (-r['score'], r['review_id']))
    if not evaluated:
        raise ValueError('No known human grades')
    grade_map = {'low': 0, 'medium': 1, 'high': 2}
    truth = [r['human_grade'] for r in evaluated]
    pred = [grade_map[r['predicted_label']] for r in evaluated]
    p, r, f, support = precision_recall_fscore_support(truth, pred, labels=[0, 1, 2], zero_division=0)
    majority = collections.Counter(truth).most_common(1)[0][0]
    result = {'total': len(scored), 'evaluated': len(evaluated), 'unknown_excluded': len(scored)-len(evaluated),
              'accuracy': float(accuracy_score(truth, pred)), 'macro_f1': float(f.mean()),
              'macro_precision': float(p.mean()), 'macro_recall': float(r.mean()),
              'per_class': {name: {'precision':float(p[i]), 'recall':float(r[i]), 'f1':float(f[i]), 'support':int(support[i])} for i,name in enumerate(['low','medium','high'])},
              'confusion_matrix_labels': ['low','medium','high'],
              'confusion_matrix_rows_true_columns_predicted': confusion_matrix(truth, pred, labels=[0,1,2]).tolist(),
              'broad_relevance': binary_metrics([g>0 for g in truth], [g>0 for g in pred]),
              'high_relevance': binary_metrics([g==2 for g in truth], [g==2 for g in pred]),
              'majority_accuracy': float(accuracy_score(truth,[majority]*len(truth))),
              'predicted_counts': dict(collections.Counter(r['predicted_label'] for r in evaluated)),
              'score_ties': dict(collections.Counter(str(r['score']) for r in evaluated)),
              'ranking': [ranking_metrics(evaluated,k) for k in [5,10,20]],
              'ranked_evaluated_records': evaluated,
              'unknown_records': [r for r in scored if r['human_grade'] is None]}
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--labels', type=Path, default=ROOT/'data/labels/r1_2026-10-04.json')
    parser.add_argument('--thesis', type=Path, default=ROOT/'config/life_health_thesis.json')
    parser.add_argument('--output', type=Path, default=ROOT/'outputs/r1_calibration_2026-10-04/metrics.json')
    args = parser.parse_args()
    data = json.loads(args.labels.read_text())
    thesis = json.loads(args.thesis.read_text())
    assert thesis['version'] == 'life-health-0.3' and thesis['stage_fit_weight'] == 0
    result = evaluate(data, thesis)
    result['provenance'] = {
        'status':'exploratory_calibration_not_held_out_evaluation', 'reviewer_count':1,
        'baseline_commit':'c28c2532c2c753e129de17c1b2ae5e3863e7a61c',
        'thesis_version':thesis['version'], 'labels_sha256':hashlib.sha256(args.labels.read_bytes()).hexdigest(),
        'thesis_sha256':hashlib.sha256(args.thesis.read_bytes()).hexdigest(),
        'baseline_sha256':hashlib.sha256((ROOT/'src/venture_sourcing/baseline.py').read_bytes()).hexdigest(),
        'sklearn_version':sklearn.__version__, 'trained_on_labels':False, 'parameters_tuned':False,
        'ranking_tie_break':'score descending, review_id ascending; tie-averaged metrics also reported',
        'sampling':'20 SEC, 20 insurance-query news, 10 broader news controls; enriched nonrepresentative calibration sample',
        'caveat':'Sparse unverified source titles and SEC industry fields; no inter-rater agreement; all 50 identities excluded from future held-out test.'}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ['ranked_evaluated_records','unknown_records']},indent=2))


if __name__ == '__main__':
    main()
