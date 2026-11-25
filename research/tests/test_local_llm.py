"""Synthetic responses test safeguards; these are not language-model findings."""
import contextlib
import copy
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import run_local_llm as runner
from evaluate_local_llm import evaluate,llm_metrics,report

class FakeClient:
    def __init__(self,fail_at=None):
        self.calls=[];self.fail_at=fail_at;self.digest='a'*64
    def fingerprint(self):return {'digest':self.digest,'details':{'format':'gguf'},'size_bytes':1400000000}
    def inspect(self):return {**self.fingerprint(),'ollama_version':'test-fixture','show':{}}
    def call(self,path,payload):
        if self.fail_at is not None and len(self.calls)==self.fail_at:raise RuntimeError('fixture interruption')
        self.calls.append(payload)
        text=json.loads(payload['messages'][1]['content'])['source_text']
        return {'model':runner.MODEL,'done':True,'done_reason':'stop','message':{'role':'assistant',
            'content':json.dumps({'label':'low','score':.1,'evidence':text[:20]})}}

class LocalLLMTests(unittest.TestCase):
    def setUp(self):
        self.path=ROOT/'outputs/development_2026-10-06/llm-requests.jsonl'
        self.rows,_=runner.load_requests(self.path)

    def test_frozen_requests_fit_and_fields_are_label_blind(self):
        self.assertEqual(len(self.rows),100)
        for row in self.rows:
            body=json.loads(row['messages'][1]['content'])
            self.assertEqual(set(body),{'thesis','source_text'})
        with tempfile.TemporaryDirectory() as tmp:
            row=copy.deepcopy(self.rows[0]);row['human_grade']=2
            path=Path(tmp)/'requests.jsonl';path.write_text(json.dumps(row)+'\n')
            with self.assertRaisesRegex(ValueError,'label-blind'):runner.load_requests(path)

    def test_stale_text_duplicate_ids_and_oversized_prompts_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'requests.jsonl';r=copy.deepcopy(self.rows[0])
            r['source_text_sha256']='stale';path.write_text(json.dumps(r)+'\n')
            with self.assertRaisesRegex(ValueError,'hash'):runner.load_requests(path)
            path.write_text((json.dumps(self.rows[0])+'\n')*2)
            with self.assertRaisesRegex(ValueError,'duplicate'):runner.load_requests(path)
            r=copy.deepcopy(self.rows[0]);body=json.loads(r['messages'][1]['content']);body['source_text']='a'*6000
            r['messages'][1]['content']=json.dumps(body);r['source_text_sha256']=runner.sha(body['source_text'])
            r['prompt_sha256']=runner.sha(r['messages'][0]['content']+'\n'+r['messages'][1]['content'])
            path.write_text(json.dumps(r)+'\n')
            with self.assertRaisesRegex(ValueError,'context'):runner.load_requests(path)

    def test_invalid_and_truncated_answers_are_preserved_as_abstentions(self):
        request=self.rows[0];response=FakeClient().call('/api/chat',{'messages':request['messages']})
        self.assertEqual(runner.prediction(request,response)['output_status'],'valid')
        for content in ['not JSON','{"label":"low","label":"high","score":1,"evidence":"x"}',
            json.dumps({'label':'high','score':True,'evidence':'invented'}),
            json.dumps({'label':'high','score':.9,'evidence':'FABRICATED EVIDENCE'}),
            json.dumps({'label':'unknown','score':.5,'evidence':''})]:
            broken=copy.deepcopy(response);broken['message']['content']=content
            p=runner.prediction(request,broken)
            self.assertEqual((p['label'],p['score'],p['output_status']),('unknown',None,'invalid_response'))
        response['done_reason']='length'
        self.assertEqual(runner.prediction(request,response)['output_status'],'invalid_response')

    def test_no_redirects_or_cloud_models(self):
        with self.assertRaisesRegex(RuntimeError,'redirect'):runner.NoRedirect().redirect_request(None)
        client=runner.LocalOllama()
        client.call=lambda *args:{'models':[{'name':runner.MODEL,'digest':'a'*64,'size':1400000000,
            'details':{'format':'gguf'},'remote_host':'https://cloud.example'}]}
        with self.assertRaisesRegex(RuntimeError,'cloud'):client.fingerprint()

    def test_resume_skips_durable_outputs_and_rejects_changed_model(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);req=root/'requests.jsonl';req.write_text('\n'.join(json.dumps(r) for r in self.rows[:3])+'\n');out=root/'run'
            client=FakeClient(fail_at=1)
            with contextlib.redirect_stdout(io.StringIO()):
                with self.assertRaisesRegex(RuntimeError,'interruption'):runner.run(req,out,client)
                resumed=FakeClient();result=runner.run(req,out,resumed)
                self.assertEqual(len(resumed.calls),2)
                self.assertEqual(len(result['predictions']),3)
                again=FakeClient();runner.run(req,out,again);self.assertEqual(len(again.calls),0)
                changed=FakeClient();changed.digest='b'*64
                with self.assertRaisesRegex(ValueError,'changed'):runner.run(req,out,changed)
            for payload in resumed.calls:
                self.assertEqual(payload['think'],False)
                self.assertNotIn('tools',payload)

    def test_end_to_end_import_uses_original_labels_and_checks_raw_answers(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)/'run';client=FakeClient()
            with contextlib.redirect_stdout(io.StringIO()):runner.run(self.path,out,client)
            result=evaluate(out/'predictions.json',ROOT/'outputs/local_minilm_2026-10-06/metrics.json')
            self.assertEqual(result['known_labels'],95);self.assertEqual(result['unknown_labels_excluded'],5)
            self.assertEqual(result['llm']['classification']['coverage']['predicted'],95)
            self.assertIn('semantic_embeddings',report(result))
            data=json.loads((out/'predictions.json').read_text());data['predictions'][0]['output_status']='tampered'
            (out/'predictions.json').write_text(json.dumps(data))
            with self.assertRaisesRegex(ValueError,'mismatch'):evaluate(out/'predictions.json',ROOT/'outputs/local_minilm_2026-10-06/metrics.json')

    def test_abstentions_stay_in_full_denominators(self):
        rows=[{'review_id':'a','grade':0},{'review_id':'b','grade':1},{'review_id':'c','grade':2}]
        p={r['review_id']:{'label':'unknown','output_status':'invalid_response'} for r in rows}
        c=llm_metrics(rows,p)
        self.assertEqual(c['accuracy']['value'],0)
        self.assertEqual(c['coverage']['predicted'],0)
        self.assertEqual(c['broad_relevance']['recall']['denominator'],2)
        self.assertEqual(c['confusion_rows_low_medium_high_columns_low_medium_high_abstain'],[[0,0,0,1]]*3)

if __name__=='__main__':unittest.main()
