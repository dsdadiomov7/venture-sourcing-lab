import json,tempfile,unittest
from pathlib import Path
from venture_sourcing.focused_study import eligibility,prepare,fingerprint,text_hash
from venture_sourcing.model_study import validate,fit_tfidf,tfidf_predict,evaluate_predictions,compare,load_llm_predictions,llm_request
ROOT=Path(__file__).resolve().parents[1]
THESIS=json.loads((ROOT/'config/life_health_thesis.json').read_text())

class FocusedStudyTests(unittest.TestCase):
    def test_hard_stage_and_date_gates(self):
        r={'title':'Example raises a Series B extension','published_date':'2026-09-27','kind':'announcement'}
        self.assertEqual(eligibility(r,THESIS,'2026-09-27')['status'],'eligible')
        for change,expected in [({'title':'Example raises Series C'},'excluded'),({'title':'Example raises funding'},'review'),
            ({'published_date':'2026-09-28'},'excluded'),({'published_date':'2026-06-29'},'excluded'),
            ({'kind':'sec_filing'},'review')]:
            self.assertEqual(eligibility({**r,**change},THESIS,'2026-09-27')['status'],expected)
        self.assertEqual(eligibility({**r,'title':'Example raises pre-seed'},THESIS,'2026-09-27')['status'],'eligible')
    def fixture(self):
        rows=[];labels=[];assign=[]
        for part,n in [('train',5),('validation',1),('test',1)]:
            for label,text in [('high','Life insurance underwriting for insurers claims automation'),('medium','Employee benefits information for employees'),('low','Consumer gaming entertainment studio')]:
                for j in range(n):
                    rid=f'{part}-{label}-{j}'; text=text+' '+rid
                    rows.append({'id':rid,'round_id':rid,'company_name':rid,'title':f'{rid} raises Series A','stage':'Series A','published_date':'2026-09-20',
                        'kind':'announcement','source_url':'https://fixture.test/'+rid,'source_text':text,'source_text_sha256':text_hash(text),
                        'text_origin':'original_source_text','text_permission':'approved','source_verified':True,'funding_event_verified':True})
                    labels.append({'id':rid,'status':'adjudicated','label':label,'reviewer_ids':['human-fixture-1','human-fixture-2'],
                        'adjudicator_id':'fixture','rationale':'Synthetic test only','evidence':text.split(' ')[0],
                        'source_text_sha256':text_hash(text),'reviewed_at':'2026-09-27T00:00:00Z'})
                    assign.append({'id':rid,'partition':part,'company_group':rid,'company_group_verified':True})
        dataset={'as_of':'2026-09-27','records':rows,'synthetic_test_fixture':True}
        lab={'dataset_sha256':fingerprint(dataset),'thesis_version':THESIS['version'],'records':labels}
        manifest={'dataset_sha256':fingerprint(dataset),'frozen_at':'2026-09-27T00:00:00Z','assignments':assign}
        return dataset,lab,manifest
    def test_leakage_and_human_evidence_guards(self):
        d,l,m=self.fixture();validate(d,l,m,THESIS)
        m['assignments'][-1]['company_group']=m['assignments'][0]['company_group']
        with self.assertRaisesRegex(ValueError,'leakage'):validate(d,l,m,THESIS)
        d,l,m=self.fixture();l['records'][-1]['reviewer_ids']=['one-human']
        with self.assertRaisesRegex(ValueError,'independent'):validate(d,l,m,THESIS)
        d,l,m=self.fixture();d['records'][0]['text_origin']='assistant_summary';m['dataset_sha256']=l['dataset_sha256']=fingerprint(d)
        with self.assertRaisesRegex(ValueError,'original source'):validate(d,l,m,THESIS)
        d,l,m=self.fixture();m['frozen_at']=None
        with self.assertRaisesRegex(ValueError,'Freeze'):validate(d,l,m,THESIS)
    def test_training_vocabulary_excludes_test_text(self):
        d,l,m=self.fixture();parts=validate(d,l,m,THESIS)
        model,_=fit_tfidf(parts['train'],parts['validation'])
        self.assertNotIn('test',model.named_steps['tfidf'].vocabulary_)
        preds=tfidf_predict(model,parts['test']);metrics,_=evaluate_predictions(parts['test'],preds)
        self.assertEqual(metrics['test_records'],3)
        self.assertEqual(metrics['ranking']['20']['effective_k'],3)
        with self.assertRaises(ValueError):evaluate_predictions(parts['test'],preds[:-1])
    def test_blocked_corpus_produces_no_metrics(self):
        d,l,m=self.fixture();m['frozen_at']=None
        with tempfile.TemporaryDirectory() as tmp:
            result=compare(d,l,m,THESIS,Path(tmp)/'report')
            self.assertEqual(result['status'],'blocked');self.assertEqual(result['models'],{})
    def test_complete_comparison_on_synthetic_fixture_only(self):
        d,l,m=self.fixture()
        with tempfile.TemporaryDirectory() as tmp:
            result=compare(d,l,m,THESIS,Path(tmp)/'synthetic-comparison')
            self.assertEqual(result['models']['keyword_rules']['status'],'evaluated')
            self.assertEqual(result['models']['tfidf_logistic_regression']['status'],'evaluated')
            self.assertEqual(result['models']['semantic_embeddings']['status'],'not_evaluated')
            self.assertEqual(result['models']['llm_assisted']['status'],'not_evaluated')
            requests=(Path(tmp)/'synthetic-comparison/llm_requests.jsonl').read_text()
            self.assertNotIn('reviewer_ids',requests)
            self.assertNotIn('Synthetic test only',requests)
    def test_llm_evidence_and_source_provenance(self):
        d,l,m=self.fixture();parts=validate(d,l,m,THESIS);preds=[]
        for r,_ in parts['test']:
            q=llm_request(r,THESIS);q.pop('messages');preds.append({**q,'label':'low','score':.1,'evidence':'invented quotation'})
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'preds.json';p.write_text(json.dumps({'model':'fixture','provider':'fixture','run_at':'2026-09-27','predictions':preds}))
            with self.assertRaisesRegex(ValueError,'evidence'):load_llm_predictions(p,parts['test'],THESIS)
    def test_packets_are_blinded_and_keep_unknowns(self):
        d={'records':[{'id':'a','title':'Example raises funding','company_name':'Example','published_date':'2026-09-20','source_url':'https://fixture.test/a'}]}
        with tempfile.TemporaryDirectory() as tmp:
            result=prepare(d,THESIS,'2026-09-27',Path(tmp)/'review')
            self.assertEqual(result['review_queue'],1)
            packet=json.loads((Path(tmp)/'review/reviewer_R1.json').read_text())
            self.assertNotIn('discovery_score',packet['records'][0]);self.assertIsNone(packet['records'][0]['relevance_label'])
