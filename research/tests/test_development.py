"""Leakage, label-blind handoff, and portable model safeguards."""
import copy
import json
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from compare_development import (group_rows,load_dataset,llm_request,import_llm,portable_export,
    portable_predict,vectorizers,split_indices,classification,sha)
from build_test_boundary import build,screen

class DevelopmentTests(unittest.TestCase):
    def setUp(self):
        self.config=json.loads((ROOT/'config/development_2026-10-06.json').read_text())

    def test_unknown_bridge_and_issuer_linkage(self):
        def row(rid,name,urls,grade):
            return dict(review_id=rid,company=name,source_urls=urls,description_url=None,description_sourced=False,features={},grade=grade)
        rows=[row('a','First Inc.',['https://www.sec.gov/Archives/edgar/data/000123/one'],0),
            row('b','Second LLC',['https://www.sec.gov/Archives/edgar/data/123/two'],None),
            row('c','Second',['https://other.example/'],2)]
        group_rows(rows)
        self.assertEqual(len({r['group'] for r in rows}),1)

    def test_real_inputs_and_single_correction(self):
        rows,_,_=load_dataset(ROOT)
        self.assertEqual(len(rows),100)
        self.assertEqual(sum(r['grade'] is not None for r in rows),95)
        self.assertEqual(next(r for r in rows if r['review_id']=='R2-012')['grade'],1)
        for r in rows:
            self.assertEqual(set(r['features']),{'title','industry','product_description'})
            self.assertEqual(r['text'],'\n'.join(r['features'].values()))
        known=[r for r in rows if r['grade'] is not None]
        x=np.array([r['text'] for r in known]);y=np.array([r['grade'] for r in known]);g=np.array([r['group'] for r in known])
        for train,test in split_indices(x,y,g,3,self.config['seed']):
            self.assertFalse(set(g[train])&set(g[test]))
            for a,b in split_indices(x[train],y[train],g[train],3,self.config['seed']+1):
                self.assertFalse(set(g[train[a]])&set(g[train[b]]))

    def test_handoff_is_label_blind_and_rejects_stale_predictions(self):
        rows,thesis,_=load_dataset(ROOT);row=copy.deepcopy(rows[0]);req=llm_request(row,thesis)
        row['grade']=2;row['rationale']='SECRET_LABEL_NOTE';row['features']['funding']='SECRET_LABEL_NOTE'
        self.assertEqual(req,llm_request(row,thesis))
        self.assertNotIn('SECRET_LABEL_NOTE',json.dumps(req))
        pred={k:v for k,v in req.items() if k!='messages'}
        pred.update(label='low',score=.1,evidence=row['text'].split('\n')[0][:20])
        payload={'provider':'fixture','model':'fixture','model_version':'fixture-v1','run_at':'2026-10-06T00:00:00Z','predictions':[pred]}
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'fixture.json';path.write_text(json.dumps(payload))
            import_llm(path,[row],thesis)
            pred['prompt_sha256']='stale';path.write_text(json.dumps(payload))
            with self.assertRaisesRegex(ValueError,'provenance'):import_llm(path,[row],thesis)
            pred['prompt_sha256']=req['prompt_sha256'];pred['evidence']='FABRICATED';path.write_text(json.dumps(payload))
            with self.assertRaisesRegex(ValueError,'excerpt'):import_llm(path,[row],thesis)

    def test_portable_models_match_and_vocabulary_does_not_see_test_text(self):
        x=['unrelated gaming','gaming consoles','adjacent employee benefits','benefits navigation','health insurance claims','life insurance underwriting']
        y=[0,0,1,1,2,2]
        for hybrid in [False,True]:
            model=Pipeline([('features',vectorizers(self.config,hybrid)),('classifier',LogisticRegression(max_iter=1000))]).fit(x,y)
            export=portable_export(model,list(range(6)),self.config)
            text=['heldoutxyz insurance benefits']
            np.testing.assert_allclose(portable_predict(export,text),model.predict_proba(text),atol=1e-12)
            self.assertNotIn('heldoutxyz',export['vectorizers'][0]['vocabulary'])

    def test_historical_pilots_and_reviewed_rows_are_excluded(self):
        registry=build(ROOT);rows,_,_=load_dataset(ROOT)
        candidate=copy.deepcopy(rows[0]);candidate['grade']=None
        result=screen({'records':[candidate]},registry)
        self.assertEqual(result['records'][0]['status'],'excluded_prior_exposure')
        pilot=next(r for r in registry['records'] if r['origin']=='original_pilot')
        candidate.update(review_id='NEW-01',company=pilot['company'],source_urls=['https://unrelated.example/article'],
            description_url=None,description_sourced=False,features={})
        self.assertEqual(screen({'records':[candidate]},registry)['records'][0]['status'],'excluded_prior_exposure')
        candidate['grade']=1
        with self.assertRaisesRegex(ValueError,'labels'):screen({'records':[candidate]},registry)

    def test_stored_metrics_recompute_from_outer_predictions(self):
        out=ROOT/'outputs/development_2026-10-06'
        if not (out/'metrics.json').exists():self.skipTest('Run comparison to verify stored metrics')
        result=json.loads((out/'metrics.json').read_text());preds=json.loads((out/'predictions.json').read_text())
        self.assertEqual(result['provenance']['script_sha256'],sha((ROOT/'scripts/compare_development.py').read_bytes()))
        for path,digest in result['provenance']['inputs_sha256'].items():
            self.assertEqual(digest,sha((ROOT/path).read_bytes()))
        y=np.asarray([r['grade'] for r in preds]);by_id={r['review_id']:r for r in preds}
        self.assertEqual(len(preds),len(by_id))
        for name in preds[0]['models']:
            p=np.asarray([r['models'][name]['predicted_grade'] for r in preds])
            self.assertEqual(classification(y,p),result['models'][name]['classification'])
        for f in result['folds']:
            self.assertFalse(set(f['train_ids'])&set(f['evaluation_ids']))
            for inner in f['inner_splits']:
                self.assertFalse(set(inner['train_ids'])&set(inner['validation_ids']))
                self.assertTrue(set(inner['train_ids']+inner['validation_ids'])<=set(f['train_ids']))
            for rid in f['evaluation_ids']:
                self.assertEqual(by_id[rid]['outer_fold'],f['fold'])

if __name__=='__main__':unittest.main()
