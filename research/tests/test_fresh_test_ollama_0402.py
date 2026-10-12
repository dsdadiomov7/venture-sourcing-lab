"""Synthetic adapter checks. No fresh company predictions or labels are generated."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import numpy as np

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import fresh_test_ollama_0402 as f
from compare_development import llm_request
from run_local_llm import prediction as op


def fixtures(n=24):
    protocol,_=f.load_setup()
    rows=[]
    for i in range(n):
        features={'title':f'Synthetic sample issuer {i} announces funding','industry':'Other Technology','product_description':f'Synthetic business description for distinct fixture company {i}, with no actual research evidence.'}
        rows.append({'review_id':f'FIX-{i:03d}','company':f'Synthetic Unique Test Company {i}',
            'features':features,'text':'\n'.join(features.values()),'description_sourced':True,
            'description_url':f'https://fixture-{i}.example.invalid/about','source_urls':[f'https://source-{i}.example.invalid/announcement'],
            'source_group':'SEC-containing' if i%2 else 'news-only','grade':None})
    return {'protocol_version':protocol.get('input_packet_protocol_version',protocol['version']),'records':rows},protocol


class FreshTestChecks(unittest.TestCase):
    def test_label_blind_and_prior_exclusion_guards(self):
        packet,protocol=fixtures();f.validate_packet(packet,protocol)
        packet['records'][0]['grade']=0
        with self.assertRaises(ValueError):f.validate_packet(packet,protocol)
        packet,_=fixtures();packet['records'][0]['company']='Numerant, Inc.'
        with self.assertRaises(ValueError):f.validate_packet(packet,protocol)

    def test_duplicate_company_and_feature_injection_guards(self):
        packet,protocol=fixtures();packet['records'][1]['description_url']=packet['records'][0]['description_url']
        with self.assertRaises(ValueError):f.validate_packet(packet,protocol)
        packet,_=fixtures();packet['records'][0]['features']['reviewer_notes']='high'
        with self.assertRaises(ValueError):f.validate_packet(packet,protocol)

    def test_labels_only_retains_evidence_failure_but_not_truncation(self):
        response={'model':'qwen3:1.7b','done':True,'done_reason':'stop','message':{'role':'assistant','content':json.dumps({'label':'medium','score':0.5,'evidence':'not an exact source quote'})}}
        self.assertEqual(f.qwen_label(response)['grade'],1)
        response['done_reason']='length'
        self.assertEqual(f.qwen_label(response)['grade'],-1)
        response['done_reason']='stop';response['message']['content']='{"label":"high","label":"low","score":0.1,"evidence":"x"}'
        self.assertEqual(f.qwen_label(response)['grade'],-1)

    def test_complete_synthetic_archive_and_tamper_rejection(self):
        packet,protocol=fixtures();rows=packet['records']
        thesis=json.loads((ROOT/'config/life_health_thesis.json').read_text())
        head=json.loads((f.BUNDLE/'minilm-head.json').read_text())
        tfidf=json.loads((ROOT/'outputs/local_minilm_2026-10-06/model.json').read_text())
        revision=json.loads((ROOT/'outputs/description_first_2026-10-09/revision-model.json').read_text())
        vectors=np.eye(384)[:len(rows)];query=np.ones(384)/np.sqrt(384)
        predictions=f.score_vectors(rows,vectors,query,head,tfidf,revision,thesis)
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);scoring=root/'scoring';scoring.mkdir();(scoring/'qwen').mkdir()
            packet_path=root/'packet.json';f.save(packet_path,packet)
            f.save(scoring/'vectors.json',{'ids':[r['review_id'] for r in rows],'company_vectors':vectors.tolist(),'thesis_vector':query.tolist()})
            requests=[llm_request(r,thesis) for r in rows]
            request_text=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in requests)
            (scoring/'requests.jsonl').write_text(request_text)
            contract=copy.deepcopy(protocol['qwen_contract']);contract.update(request_count=len(rows),requests_sha256=hashlib.sha256(request_text.encode()).hexdigest())
            f.save(scoring/'qwen/manifest.json',{'contract':contract})
            for i,(p,req) in enumerate(zip(predictions,requests),1):
                response={'model':'qwen3:1.7b','done':True,'done_reason':'stop','message':{'role':'assistant','content':json.dumps({'label':'medium','score':0.5,'evidence':'Synthetic' if i!=2 else 'Unsupported quote'})}}
                operational=op(req,response)
                f.save(scoring/'qwen'/f'record-{i:03d}.json',{'request_sha256':hashlib.sha256(json.dumps(req,sort_keys=True).encode()).hexdigest(),'raw_response':response,'prediction':operational})
                p['methods']['qwen_labels']=f.qwen_label(response)
                p['methods']['qwen_evidence_checked']={'grade':1 if i!=2 else -1,'score':0.5 if i!=2 else None,'status':operational['output_status']}
            f.save(scoring/'predictions.json',{'protocol_version':protocol['version'],'packet_sha256':f.sha(packet_path),'readiness_sha256':f.sha(f.BUNDLE/'readiness.json'),'records':predictions})
            f.save(scoring/'manifest.json',{'files_sha256':{str(p.relative_to(scoring)):f.sha(p) for p in scoring.rglob('*') if p.is_file()}})
            labels=root/'labels.json';f.save(labels,{'packet_sha256':f.sha(packet_path),'records':[{'review_id':r['review_id'],'company':r['company'],'relevance':'Unknown' if i==0 else ['Low','Medium','High'][i%3]} for i,r in enumerate(rows)]})
            # Keep software fixtures fast. Real frozen protocol still requires 2,000 resamples.
            test_protocol=copy.deepcopy(protocol);test_protocol['bootstrap']['iterations']=3
            with patch.object(f,'load_setup',return_value=(test_protocol,{})):
                f.evaluate(packet_path,scoring/'predictions.json',labels,root/'evaluation')
                result=json.loads((root/'evaluation/metrics.json').read_text())
                self.assertEqual(result['known_labels'],23);self.assertEqual(result['unknown_excluded'],1)
                self.assertEqual(result['methods']['qwen_labels']['coverage'],1)
                self.assertLess(result['methods']['qwen_evidence_checked']['coverage'],1)
                p=json.loads((scoring/'predictions.json').read_text());p['records'][1]['methods']['tfidf']['grade']=2-p['records'][1]['methods']['tfidf']['grade'];f.save(scoring/'predictions.json',p)
                with self.assertRaises(ValueError):f.evaluate(packet_path,scoring/'predictions.json',labels,root/'altered')

if __name__=='__main__':unittest.main()
