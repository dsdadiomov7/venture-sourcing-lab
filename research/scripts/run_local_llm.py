"""Run frozen, label-blind requests through local Ollama; Python standard library only.

python research/scripts/run_local_llm.py
Rerun the identical command to resume. No downloads or model training occur here.
"""
import argparse
import fcntl
import hashlib
import json
import math
import os
import platform
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, ProxyHandler, HTTPRedirectHandler, build_opener

ROOT=Path(__file__).resolve().parents[1]
ORIGIN='http://127.0.0.1:11434'
MODEL='qwen3:1.7b'
OPTIONS={'temperature':0,'seed':20261008,'num_ctx':4096,'num_predict':512}
SCHEMA={'type':'object','properties':{'label':{'type':'string','enum':['low','medium','high','unknown']},
    'score':{'type':['number','null'],'minimum':0,'maximum':1},'evidence':{'type':'string'}},
    'required':['label','score','evidence'],'additionalProperties':False}
VERSION='local-llm-2026-10-08-v1'

def sha(value):return hashlib.sha256(value.encode() if isinstance(value,str) else value).hexdigest()
def now():return datetime.now(timezone.utc).isoformat()
def strict_json(value):
    def pairs(items):
        obj={}
        for key,item in items:
            if key in obj:raise ValueError('Duplicate JSON key: '+key)
            obj[key]=item
        return obj
    def invalid(value):raise ValueError('Nonfinite JSON number: '+value)
    return json.loads(value,object_pairs_hook=pairs,parse_constant=invalid)

def save(path,value):
    tmp=path.with_name(path.name+'.tmp')
    with tmp.open('w') as f:
        json.dump(value,f,indent=2,ensure_ascii=False,allow_nan=False);f.write('\n');f.flush();os.fsync(f.fileno())
    tmp.replace(path)

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):raise RuntimeError('Local endpoint attempted a redirect; stopped.')

class LocalOllama:
    def __init__(self,timeout=300):
        self.timeout=timeout
        self.opener=build_opener(ProxyHandler({}),NoRedirect())
    def call(self,path,payload=None):
        if path not in ['/api/tags','/api/show','/api/version','/api/chat']:
            raise ValueError('Unsupported local endpoint')
        req=Request(ORIGIN+path,data=None if payload is None else json.dumps(payload).encode(),
            headers={'Content-Type':'application/json'})
        try:
            with self.opener.open(req,timeout=self.timeout) as response:
                raw=response.read(4*1024*1024+1)
                if len(raw)>4*1024*1024:raise RuntimeError('Unexpectedly large local response')
                result=strict_json(raw)
                if not isinstance(result,dict):raise RuntimeError('Expected a JSON object from Ollama')
                if result.get('error'):raise RuntimeError('Ollama returned an error; run stopped without retries.')
                return result
        except HTTPError as exc:
            raise RuntimeError(f'Local Ollama HTTP {exc.code}; no retry was made.') from None
        except (URLError,TimeoutError,OSError) as exc:
            raise RuntimeError('Cannot reach local Ollama or request timed out. Open Ollama, then rerun this command to resume.') from exc
    def fingerprint(self):
        entries=[r for r in self.call('/api/tags').get('models',[]) if r.get('name')==MODEL]
        if len(entries)!=1:raise RuntimeError('Model is not installed. Run: ollama pull '+MODEL)
        tag=entries[0];digest=tag.get('digest','')
        if not re.fullmatch(r'(sha256:)?[0-9a-f]{64}',digest):raise RuntimeError('Missing model digest')
        if tag.get('remote_host') or tag.get('remote_model') or tag.get('details',{}).get('format')!='gguf' or tag.get('size',0)<100000000:
            raise RuntimeError('A downloaded local GGUF model is required; cloud models are not allowed.')
        return {'digest':digest,'details':tag.get('details',{}),'size_bytes':tag['size']}
    def inspect(self):
        fingerprint=self.fingerprint()
        shown=self.call('/api/show',{'model':MODEL})
        if shown.get('remote_host') or shown.get('remote_model') or not shown.get('model_info'):
            raise RuntimeError('Local model metadata is unavailable; no inference sent.')
        version=self.call('/api/version').get('version')
        if not isinstance(version,str) or not version:raise RuntimeError('Ollama version missing')
        # Do not retain local blob filesystem paths from the Modelfile.
        return {**fingerprint,'ollama_version':version,'show':{k:shown.get(k) for k in
            ['details','model_info','capabilities','parameters','template','license']}}

def load_requests(path):
    raw=path.read_bytes();rows=[];seen=set()
    required={'id','source_text_sha256','thesis_version','prompt_sha256','messages'}
    for line in raw.decode().splitlines():
        if not line.strip():continue
        r=strict_json(line)
        if not isinstance(r,dict) or set(r)!=required:raise ValueError('Request fields must contain only the frozen label-blind schema')
        if not isinstance(r['id'],str) or not r['id'] or r['id'] in seen:raise ValueError('Missing or duplicate request ID')
        seen.add(r['id']);messages=r['messages']
        if not isinstance(messages,list) or len(messages)!=2:raise ValueError('Expected system and user messages only')
        for msg,role in zip(messages,['system','user']):
            if set(msg)!={'role','content'} or msg['role']!=role or not isinstance(msg['content'],str):raise ValueError('Invalid message')
        body=strict_json(messages[1]['content'])
        if set(body)!={'thesis','source_text'} or not all(isinstance(v,str) and v.strip() for v in body.values()):
            raise ValueError('Only thesis and source_text may enter the user message')
        if sha(body['source_text'])!=r['source_text_sha256'] or sha(messages[0]['content']+'\n'+messages[1]['content'])!=r['prompt_sha256']:
            raise ValueError('Request text or prompt hash mismatch')
        # Conservative byte bound (larger than expected token count), reserving template/schema/output space.
        if sum(len(m['content'].encode()) for m in messages)+OPTIONS['num_predict']+1024>OPTIONS['num_ctx']:
            raise ValueError('Input exceeds conservative context limit; do not silently truncate: '+r['id'])
        rows.append(r)
    if not rows:raise ValueError('No requests')
    return rows,sha(raw)

def prediction(request,response):
    base={k:request[k] for k in ['id','source_text_sha256','thesis_version','prompt_sha256']}
    try:
        if response.get('model')!=MODEL or response.get('done') is not True or response.get('done_reason')!='stop':
            raise ValueError('Incomplete generation or model identity mismatch')
        msg=response['message']
        if msg.get('role')!='assistant' or msg.get('tool_calls'):raise ValueError('Unexpected response type')
        p=strict_json(msg['content'])
        if not isinstance(p,dict) or set(p)!={'label','score','evidence'}:raise ValueError('Invalid response schema')
        if p['label'] not in ['low','medium','high','unknown']:raise ValueError('Invalid label')
        evidence=p['evidence'];source=strict_json(request['messages'][1]['content'])['source_text']
        if not isinstance(evidence,str) or len(evidence.split())>20 or (evidence and evidence not in source):raise ValueError('Evidence is not an exact source excerpt of at most 20 words')
        if p['label']=='unknown':
            if p['score'] is not None:raise ValueError('Unknown label requires a null score')
        else:
            if type(p['score']) not in [int,float] or not math.isfinite(p['score']) or not 0<=p['score']<=1:raise ValueError('Invalid relevance score')
            if not evidence.strip():raise ValueError('Known label requires source evidence')
        return {**base,**p,'output_status':'model_abstention' if p['label']=='unknown' else 'valid','validation_error':None}
    except (ValueError,KeyError,TypeError) as exc:
        # Preserve the raw answer separately. Invalid answers become operational abstentions,
        # never dropped records or invented low-relevance judgments.
        return {**base,'label':'unknown','score':None,'evidence':'','output_status':'invalid_response','validation_error':str(exc)}

def run(request_path,out,client):
    requests,request_hash=load_requests(request_path)
    out.mkdir(parents=True,exist_ok=True)
    with (out/'run.lock').open('a') as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:raise RuntimeError('This output folder already has a running process') from None
        metadata=client.inspect()
        contract={'runner_version':VERSION,'script_sha256':sha(Path(__file__).read_bytes()),'requests_sha256':request_hash,
            'model':MODEL,'model_digest':metadata['digest'],'ollama_version':metadata['ollama_version'],
            'options':OPTIONS,'think':False,'format':SCHEMA,'request_count':len(requests)}
        manifest_path=out/'manifest.json'
        if manifest_path.exists():
            manifest=strict_json(manifest_path.read_text())
            if manifest['contract']!=contract:raise ValueError('Run inputs/model/runtime changed. Use a new output folder; old results are preserved.')
        else:
            if any(out.glob('record-*.json')) or (out/'predictions.json').exists():raise ValueError('Output has records but no manifest')
            manifest={'contract':contract,'run_at':now(),'provider':'ollama-local','host_environment':{
                'python':platform.python_version(),'system':platform.system(),'release':platform.release(),'machine':platform.machine()},
                'model_metadata':metadata,'api_cost_usd':0,'local_electricity_cost_measured':False,
                'policy':'Fixed prompt, one attempt per durably saved record, no label access or prompt tuning. Invalid answers count as abstentions.'}
            save(manifest_path,manifest)
        entries=[]
        for i,request in enumerate(requests,1):
            path=out/f'record-{i:03d}.json'
            if path.exists():
                entry=strict_json(path.read_text())
                if entry['request_sha256']!=sha(json.dumps(request,sort_keys=True)) or entry['prediction']!=prediction(request,entry['raw_response']):
                    raise ValueError('Saved result failed integrity check: '+path.name)
            else:
                if client.fingerprint()['digest']!=metadata['digest']:raise RuntimeError('Model changed during run')
                payload={'model':MODEL,'messages':request['messages'],'stream':False,'think':False,
                    'format':SCHEMA,'options':OPTIONS,'keep_alive':'5m'}
                started=time.perf_counter()
                response=client.call('/api/chat',payload)
                entry={'request_sha256':sha(json.dumps(request,sort_keys=True)),'recorded_at':now(),
                    'runtime_seconds':time.perf_counter()-started,'raw_response':response,'prediction':prediction(request,response)}
                if client.fingerprint()['digest']!=metadata['digest']:raise RuntimeError('Model changed during generation; result not accepted')
                save(path,entry)
            entries.append(entry)
            print(f"{i}/{len(requests)} {request['id']}: {entry['prediction']['output_status']}",flush=True)
        if client.fingerprint()['digest']!=metadata['digest']:raise RuntimeError('Model changed before completion')
        predictions=[e['prediction'] for e in entries]
        result={'status':'complete','provider':'ollama-local','model':MODEL,'model_version':metadata['digest'],
            'run_at':manifest['run_at'],'completed_at':now(),'runtime_seconds':sum(e['runtime_seconds'] for e in entries),
            'runtime_basis':'Sum of measured inference request wall times; excludes downloads, gaps and metadata calls',
            'cost_usd':0,'cost_basis':'Local inference API charges only; electricity/hardware not measured',
            'requests_sha256':request_hash,'contract':contract,'predictions':predictions,
            'summary':{status:sum(p['output_status']==status for p in predictions) for status in ['valid','model_abstention','invalid_response']}}
        save(out/'predictions.json',result)
        print('Finished. Next run evaluate_local_llm.py using this predictions.json.',flush=True)
        return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--requests',type=Path,default=ROOT/'outputs/development_2026-10-06/llm-requests.jsonl')
    parser.add_argument('--output',type=Path,default=ROOT/'outputs/local-llm-run')
    args=parser.parse_args()
    try:run(args.requests,args.output,LocalOllama())
    except KeyboardInterrupt:print('\nStopped. Rerun the same command to resume saved progress.',file=sys.stderr);sys.exit(130)
    except (RuntimeError,ValueError,OSError) as exc:print(str(exc),file=sys.stderr);sys.exit(1)

if __name__=='__main__':main()
