"""Numerical/provenance checks, not evidence of model performance."""
import copy
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import compare_thesis_similarity as experiment


class ThesisSimilarityTests(unittest.TestCase):
    def test_cosine_geometry_and_scale_invariance(self):
        scores = experiment.cosine_scores([[2, 0], [0, 3], [-4, 0]], [5, 0])
        np.testing.assert_allclose(scores, [1, 0, -1])

    def test_reject_bad_embeddings(self):
        for vectors, query in [([[0, 0]], [1, 0]), ([[1, np.nan]], [1, 0]),
                               ([[1, 0]], [0, 0]), ([[1, 0]], [1])]:
            with self.assertRaises(ValueError):
                experiment.cosine_scores(vectors, query)

    def test_frozen_baselines_and_unknown_exclusion(self):
        rows, predictions, metrics, _ = experiment.load_inputs()
        # Deliberately tied synthetic scores test tie averaging, not encoder quality.
        tied = np.ones(len(rows))
        result = experiment.evaluate_scores(rows, predictions, metrics, tied)
        self.assertEqual(result['known_labels'], 95)
        self.assertEqual(result['unknown_excluded'], 5)
        for f in result['folds']:
            pool = [p for p in predictions if p['outer_fold'] == f['fold']]
            fraction = sum(p['grade'] > 0 for p in pool) / len(pool)
            for value in f['methods']['direct_thesis_similarity']:
                self.assertAlmostEqual(value['precision'], fraction)
                self.assertAlmostEqual(value['recall'], value['k'] / len(pool))
        for i, row in enumerate(rows):
            if row['grade'] is None:
                tied[i] = -999
        self.assertEqual(result, experiment.evaluate_scores(rows, predictions, metrics, tied))

    def test_detect_reference_metric_corruption(self):
        rows, predictions, metrics, _ = experiment.load_inputs()
        altered = copy.deepcopy(metrics)
        altered['folds'][0]['models']['semantic_embeddings']['ranking'][0]['precision'] = 0
        with self.assertRaises(ValueError):
            experiment.evaluate_scores(rows, predictions, altered, np.ones(len(rows)))

    def test_checkpoint_mismatch_fails_closed(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder)
            (path / 'config.json').write_text('original')
            expected = {'config.json': experiment.digest(path / 'config.json')}
            self.assertEqual(experiment.find_model(path, expected), path.resolve())
            (path / 'config.json').write_text('changed')
            with self.assertRaises(ValueError):
                experiment.find_model(path, expected)

    def test_missing_or_mutated_frozen_data_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                experiment.load_inputs(Path(folder))

    def test_report_contains_evaluation_boundaries(self):
        rows, predictions, metrics, _ = experiment.load_inputs()
        report = experiment.render_report(experiment.evaluate_scores(rows, predictions, metrics, np.ones(len(rows))))
        for label in ['Development evidence only', '95 known labels', '5 Unknown excluded',
                      'not probabilities', 'NDCG', 'Direct thesis similarity']:
            self.assertIn(label, report)
        self.assertNotIn('<script', report)


if __name__ == '__main__':
    unittest.main()
