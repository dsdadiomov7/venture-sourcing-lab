"""Targeted checks for unknown handling, leakage and score ties."""
import copy
import importlib.util
import json
from pathlib import Path
import unittest
from sklearn.metrics import ndcg_score

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('r1_eval', ROOT/'scripts/evaluate_r1_calibration.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class CalibrationChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads((ROOT/'data/labels/r1_2026-10-04.json').read_text())
        cls.thesis = json.loads((ROOT/'config/life_health_thesis.json').read_text())
        cls.result = module.evaluate(cls.data, cls.thesis)

    def test_unknown_exclusion_and_denominators(self):
        self.assertEqual(self.result['evaluated'], 47)
        self.assertEqual(len(self.result['unknown_records']), 3)
        self.assertEqual(sum(sum(r) for r in self.result['confusion_matrix_rows_true_columns_predicted']),47)
        self.assertEqual(self.result['broad_relevance']['confusion_matrix_tn_fp_fn_tp'],[20,1,24,2])

    def test_human_labels_cannot_change_features_or_scores(self):
        changed = copy.deepcopy(self.data)
        for row in changed['records']:
            if row['relevance_grade'] is not None:
                row['relevance_grade'] = 2-row['relevance_grade']
            row['labels_original'] = {key:'life insurance health plan' for key in row['labels_original']}
            row['rationale'] = 'life insurance health plan'
        actual = module.evaluate(changed, self.thesis)
        get_scores = lambda r: {x['review_id']:(x['features'],x['score']) for x in r['ranked_evaluated_records']}
        self.assertEqual(get_scores(self.result),get_scores(actual))

    def test_tie_averaged_ndcg_matches_independent_library(self):
        rows = self.result['ranked_evaluated_records']
        gains = [[2**r['human_grade']-1 for r in rows]]
        scores = [[r['score'] for r in rows]]
        for result in self.result['ranking']:
            self.assertAlmostEqual(result['tie_averaged_ndcg_exponential_gain'],ndcg_score(gains,scores,k=result['k'],ignore_ties=False))

    def test_all_tied_order_is_averaged(self):
        rows = [{'human_grade':2,'score':0},{'human_grade':0,'score':0}]
        result = module.ranking_metrics(rows,1)
        self.assertAlmostEqual(result['tie_averaged_high_precision'],0.5)
        self.assertAlmostEqual(result['tie_averaged_ndcg_exponential_gain'],0.5)


if __name__ == '__main__':
    unittest.main()
