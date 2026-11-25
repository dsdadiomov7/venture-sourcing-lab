"""Metric and inference checks independent of the R2 performance outcome."""
import importlib.util
import itertools
import json
from pathlib import Path
import unittest

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('r2',ROOT/'scripts/evaluate_r2_holdout.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)

class MetricsTest(unittest.TestCase):
    def test_tied_boundary_matches_exhaustive_permutations(self):
        grades=[2,1,0,0];scores=[3,1,1,1]
        metric=m.rank_metrics(grades,scores,2)
        precision=np.mean([sum(g>0 for g in [2,*p][:2])/2 for p in itertools.permutations([1,0,0])])
        self.assertAlmostEqual(metric['precision'],precision)
        self.assertAlmostEqual(metric['recall'],2/3)

    def test_unknown_bounds_keep_rank_slots(self):
        # The second slot is unknown: exclusion would incorrectly promote the third row.
        low=m.rank_metrics([2,0,2],[3,2,1],2)['precision']
        high=m.rank_metrics([2,1,2],[3,2,1],2)['precision']
        self.assertEqual((low,high),(.5,1.0))

    def test_undefined_ratios(self):
        metric=m.binary(np.asarray([True,False]),np.asarray([False,False]))
        self.assertIsNone(metric['precision']['value'])
        self.assertEqual(metric['recall']['value'],0)
        self.assertEqual(metric['f1'],0)
        self.assertIsNone(m.rank_metrics([0,0],[2,1],2)['recall'])
        self.assertEqual(m.rank_metrics([0],[1],2)['status'],'unavailable_pool_smaller_than_k')

    def test_wilson_known_case(self):
        a=m.fraction(4,4)
        self.assertAlmostEqual(a['wilson_95'][0],.5101091635454027)
        self.assertAlmostEqual(a['wilson_95'][1],1)

    def test_export_matches_sklearn_predict_proba(self):
        model=json.loads((ROOT/'outputs/r1_ml_2026-10-05/model.json').read_text())
        texts=['health insurance claims payer workflow','construction logistics','']
        params={**model['tfidf_parameters'],'ngram_range':tuple(model['tfidf_parameters']['ngram_range'])}
        vec=TfidfVectorizer(**params,vocabulary=model['vocabulary']);vec.idf_=np.asarray(model['idf'])
        clf=LogisticRegression()
        clf.classes_=np.asarray(model['classes']);clf.coef_=np.asarray(model['coefficients'])
        clf.intercept_=np.asarray(model['intercepts']);clf.n_features_in_=len(model['vocabulary'])
        np.testing.assert_allclose(m.exported_predict(model,texts),clf.predict_proba(vec.transform(texts)),atol=1e-12)

if __name__=='__main__':unittest.main()
