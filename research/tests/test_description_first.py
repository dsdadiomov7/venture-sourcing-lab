"""Verify feature isolation and saved revision arithmetic; not fresh-test evidence."""
import hashlib
import json
import sys
import unittest
from pathlib import Path

import numpy as np
from sklearn.metrics import confusion_matrix, f1_score, accuracy_score

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from evaluate_description_first import revised_text
from compare_development import portable_predict
from compare_thesis_similarity import load_inputs
from evaluate_r2_holdout import rank_metrics


class DescriptionFirstChecks(unittest.TestCase):
    def test_feature_allowlist_and_label_independence(self):
        row = {'description_sourced': True, 'features': {'title': 'exclude headline',
               'industry': 'Insurance', 'product_description': 'Business evidence'},
               'text': 'original', 'grade': 2, 'reviewer_notes': 'exclude notes'}
        self.assertEqual(revised_text(row), 'Insurance\nBusiness evidence')
        row.update(grade=0, reviewer_notes='other notes')
        self.assertEqual(revised_text(row), 'Insurance\nBusiness evidence')

    def test_missing_unsourced_or_blank_description_fallback(self):
        row = {'description_sourced': False, 'features': {'product_description': 'Unsourced'}, 'text': 'original'}
        self.assertEqual(revised_text(row), 'original')
        row['description_sourced'] = True
        row['features']['product_description'] = '  '
        self.assertEqual(revised_text(row), 'original')
        row['features'] = {}
        self.assertEqual(revised_text(row), 'original')

    def test_archive_hashes_and_primary_metrics(self):
        folder = ROOT / 'outputs/description_first_2026-10-09'
        manifest = json.loads((folder / 'manifest.json').read_text())
        for name, digest in manifest['files_sha256'].items():
            self.assertEqual(hashlib.sha256((folder / name).read_bytes()).hexdigest(), digest)
        rows, reference, _, _ = load_inputs()
        pred = json.loads((folder / 'predictions.json').read_text())
        metrics = json.loads((folder / 'metrics.json').read_text())
        known = {r['review_id']: r for r in rows if r['grade'] is not None}
        self.assertEqual(len(pred), 95)
        self.assertEqual({p['review_id'] for p in pred}, set(known))
        reference_by = {r['review_id']: r for r in reference}
        for p in pred:
            self.assertEqual(p['grade'], known[p['review_id']]['grade'])
            self.assertEqual(p['outer_fold'], reference_by[p['review_id']]['outer_fold'])
            np.testing.assert_allclose(p['original']['probabilities'], reference_by[p['review_id']]['models']['inner_selected']['probabilities'], atol=1e-10, rtol=0)
        for method in ('original', 'description_first'):
            grades = [p['grade'] for p in pred]
            predicted = [p[method]['grade'] for p in pred]
            c = metrics['models'][method]['classification']
            self.assertAlmostEqual(f1_score(grades, predicted, average='macro', labels=[0, 1, 2]), c['macro_f1'], places=12)
            self.assertAlmostEqual(accuracy_score(grades, predicted), c['accuracy']['value'], places=12)
            self.assertEqual(confusion_matrix(grades, predicted, labels=[0, 1, 2]).tolist(), c['confusion_rows_actual_columns_predicted'])
            for p in pred:
                np.testing.assert_allclose(sum(p[method]['probabilities']), 1, atol=1e-12)
                self.assertEqual(p[method]['grade'], int(np.argmax(p[method]['probabilities'])))
                self.assertAlmostEqual(p[method]['score'], np.dot(p[method]['probabilities'], [0, 1, 3]), places=12)
            for f in metrics['models'][method]['folds']:
                pool = [p for p in pred if p['outer_fold'] == f['fold']]
                for r in f['ranking']:
                    recomputed = rank_metrics([p['grade'] for p in pool], [p[method]['score'] for p in pool], r['k'])
                    self.assertEqual(recomputed, r)

    def test_portable_model_and_example_error_counts(self):
        folder = ROOT / 'outputs/description_first_2026-10-09'
        rows, _, _, _ = load_inputs()
        known = [r for r in rows if r['grade'] is not None]
        model = json.loads((folder / 'revision-model.json').read_text())
        self.assertEqual(model['training_ids'], [r['review_id'] for r in known])
        probs = portable_predict(model, [revised_text(r) for r in known])
        self.assertEqual(probs.shape, (95, 3))
        self.assertTrue(np.isfinite(probs).all())
        np.testing.assert_allclose(probs.sum(axis=1), 1, atol=1e-12)
        errors = json.loads((folder / 'error-analysis.json').read_text())
        pred = json.loads((folder / 'predictions.json').read_text())
        before = np.array([p['original']['grade'] != p['grade'] for p in pred])
        after = np.array([p['description_first']['grade'] != p['grade'] for p in pred])
        self.assertEqual(errors['fixed_original_errors'], int(sum(before & ~after)))
        self.assertEqual(errors['introduced_errors'], int(sum(~before & after)))


if __name__ == '__main__':
    unittest.main()
