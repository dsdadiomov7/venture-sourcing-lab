import copy
import json
from pathlib import Path
import sys
import unittest
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from train_r1_classifier import prepare, make_search, export_model, predict_export, ranking


class ClassifierChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.labels=json.loads((ROOT/'data/labels/r1_2026-10-04.json').read_text())
        cls.thesis=json.loads((ROOT/'config/life_health_thesis.json').read_text())
        cls.descriptions=json.loads((ROOT/'data/enrichment/r1_company_descriptions_2026-10-05.json').read_text())
        cls.config=json.loads((ROOT/'config/r1_ml_protocol.json').read_text())

    def test_labels_and_notes_cannot_enter_features(self):
        before,_=prepare(self.labels,self.thesis,self.descriptions)
        changed=copy.deepcopy(self.labels)
        for r in changed['records']:
            if r['relevance_grade'] is not None:
                r['relevance_grade']=(r['relevance_grade']+1)%3
            r['rationale']='LEAKAGE_SENTINEL'
            r['labels_original']['strategic_relevance']='LEAKAGE_SENTINEL'
        after,_=prepare(changed,self.thesis,self.descriptions)
        self.assertEqual([(r['review_id'],r['text'],r['keyword_score']) for r in before],
                         [(r['review_id'],r['text'],r['keyword_score']) for r in after])
        self.assertEqual(len(before),47)
        unknown={r['review_id'] for r in self.labels['records'] if r['relevance_grade'] is None}
        self.assertFalse(unknown & {r['review_id'] for r in before})

    def test_shared_source_stays_in_same_group(self):
        labels=copy.deepcopy(self.labels)
        known=[r for r in labels['records'] if r['relevance_grade'] is not None]
        known[1]['evidence'][0]['values_as_supplied']['Source URL']=known[0]['evidence'][0]['values_as_supplied']['Source URL']
        rows,_=prepare(labels,self.thesis,self.descriptions)
        groups={r['review_id']:r['group'] for r in rows}
        self.assertEqual(groups[known[0]['review_id']],groups[known[1]['review_id']])

    def test_export_and_fold_local_vocabulary(self):
        texts=np.asarray(['benefits navigation employer','benefits employer insurance','insurer plan benefits',
                          'clinical trial medicine','medical equipment clinic','clinical patient treatment',
                          'gaming console consumer','consumer gaming platform','gaming entertainment players'])
        y=np.asarray([2,2,2,1,1,1,0,0,0]); groups=np.asarray([str(i) for i in range(9)])
        search,splits=make_search(self.config,texts,y,groups,7)
        search.fit(texts,y)
        model=export_model(search.best_estimator_,self.config,groups.tolist())
        test=['noveltokenseenonlyattest insurer benefits','gaming','']
        np.testing.assert_allclose(predict_export(model,test),search.predict_proba(test),atol=1e-12)
        self.assertNotIn('noveltokenseenonlyattest',model['vocabulary'])
        for train,val in splits: self.assertFalse(set(groups[train]) & set(groups[val]))

    def test_ranking_does_not_silently_shrink_k(self):
        rows=[{'review_id':'a','grade':2},{'review_id':'b','grade':0}]
        self.assertEqual(ranking(rows,[0,0],10)['status'],'unavailable_pool_smaller_than_k')
        self.assertAlmostEqual(ranking(rows,[0,0],1)['tie_averaged_broad_precision'],0.5)


if __name__=='__main__': unittest.main()
