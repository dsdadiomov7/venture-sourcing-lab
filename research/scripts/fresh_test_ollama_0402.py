"""Frozen, label-blind inference and separate evaluation for a new company packet.

Commands: score --packet PATH --output NEW_DIR [--model PATH]
          evaluate --packet PATH --predictions PATH --labels PATH --output NEW_DIR
Label JSON has one record per company: review_id, company, relevance (Low/Medium/High/Unknown).
No model training or automatic downloads. Never use development rows as fresh test rows.
"""
import argparse
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path

import numpy as np
from sklearn.metrics import f1_score

from compare_development import ROOT, identity_keys, group_rows, portable_predict, classification, llm_request
from compare_thesis_similarity import cosine_scores, find_model
from evaluate_description_first import revised_text
from evaluate_r2_holdout import rank_metrics
from run_local_llm import LocalOllama, run as run_qwen, prediction as operational_prediction, strict_json
from venture_sourcing.baseline import score_record

BUNDLE = ROOT / 'outputs/final_test_runtime_2026-10-11'
LABELS = {'Low': 0, 'Medium': 1, 'High': 2, 'Unknown': None}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + '\n')


def load_setup():
    manifest = json.loads((BUNDLE / 'readiness.json').read_text())
    for name, value in manifest['files_sha256'].items():
        if sha(ROOT / name) != value:
            raise ValueError('Frozen study file changed: ' + name)
    return json.loads((BUNDLE / 'protocol.json').read_text()), manifest


def validate_packet(packet, protocol):
    if packet['protocol_version'] != protocol.get('input_packet_protocol_version', protocol['version']):
        raise ValueError('Packet uses another protocol')
    rows = packet['records']
    if not 1 <= len(rows) <= protocol['target_n'] or len({r['review_id'] for r in rows}) != len(rows):
        raise ValueError('Invalid packet size or duplicate IDs')
    registry = json.loads((ROOT / 'outputs/final_test_boundary_2026-10-06/registry.json').read_text())
    excluded = {tuple(key) for row in registry['records'] for key in row['identity_keys']}
    for r in rows:
        if r.get('grade') is not None or r.get('label') is not None or r.get('relevance') is not None:
            raise ValueError('Scoring packet must not contain labels')
        if not r['company'].strip() or not r['source_urls'] or r['source_group'] not in protocol['strata']:
            raise ValueError('Missing company evidence or source stratum')
        if set(r['features']) != {'title', 'industry', 'product_description'}:
            raise ValueError('Unexpected feature fields')
        if r['text'] != '\n'.join(r['features'][k] for k in ['title', 'industry', 'product_description']):
            raise ValueError('Source text differs from allowed fields')
        if not r['text'].strip() or excluded.intersection(identity_keys(r)):
            raise ValueError('Empty text or prior-review overlap: ' + r['review_id'])
    grouped = group_rows([{**r, 'features': dict(r['features'])} for r in rows])
    if len({r['group'] for r in grouped}) != len(rows):
        raise ValueError('Duplicate/shared-evidence companies in test packet')
    return rows


def linear_probabilities(head, vectors):
    vectors = np.asarray(vectors, dtype=float)
    norms = np.linalg.norm(vectors, axis=1)
    if vectors.ndim != 2 or vectors.shape[1] != head['dimension'] or not np.isfinite(vectors).all() or np.any(norms == 0):
        raise ValueError('Invalid classifier embeddings')
    logits = (vectors / norms[:, None]) @ np.asarray(head['coefficients']).T + np.asarray(head['intercepts'])
    logits -= logits.max(axis=1, keepdims=True)
    probs = np.exp(logits)
    return probs / probs.sum(axis=1, keepdims=True)


def score_vectors(rows, vectors, query, head, tfidf, revision, thesis):
    if len(vectors) != len(rows):
        raise ValueError('Vector count mismatch')
    original = portable_predict(tfidf, [r['text'] for r in rows])
    changed = portable_predict(revision, [revised_text(r) for r in rows])
    semantic = linear_probabilities(head, vectors)
    similarity = cosine_scores(vectors, query)
    result = []
    for i, r in enumerate(rows):
        keyword = score_record({**r['features'], 'stage_normalized': 'unknown'}, thesis)
        methods = {'keywords': {'grade': ['low', 'medium', 'high'].index(keyword['baseline_label']), 'score': keyword['baseline_score']},
                   'direct_similarity': {'grade': None, 'score': float(similarity[i])}}
        for name, probabilities in [('tfidf', original), ('minilm_classifier', semantic), ('description_first', changed)]:
            methods[name] = {'grade': int(probabilities[i].argmax()), 'score': float(probabilities[i] @ [0, 1, 3]),
                             'probabilities': probabilities[i].tolist()}
        result.append({'review_id': r['review_id'], 'methods': methods})
    return result


def qwen_label(response):
    # Primary label scoring excludes only the evidence compliance gate.
    try:
        if response.get('model') != 'qwen3:1.7b' or response.get('done') is not True or response.get('done_reason') != 'stop':
            raise ValueError('Incomplete generation')
        msg = response['message']
        if msg.get('role') != 'assistant' or msg.get('tool_calls'):
            raise ValueError('Wrong response type')
        value = strict_json(msg['content'])
        if set(value) != {'label', 'score', 'evidence'} or not isinstance(value['evidence'], str):
            raise ValueError('Schema mismatch')
        if value['label'] not in ['low', 'medium', 'high', 'unknown']:
            raise ValueError('Unknown class')
        if value['label'] == 'unknown':
            if value['score'] is not None:
                raise ValueError('Unknown must have null score')
            return {'grade': -1, 'score': None, 'status': 'model_abstention'}
        if type(value['score']) not in [int, float] or not math.isfinite(value['score']) or not 0 <= value['score'] <= 1:
            raise ValueError('Score invalid')
        return {'grade': ['low', 'medium', 'high'].index(value['label']), 'score': value['score'], 'status': 'valid'}
    except (ValueError, KeyError, TypeError):
        return {'grade': -1, 'score': None, 'status': 'invalid_response'}


def score(packet_path, output, model_path):
    protocol, manifest = load_setup()
    packet = json.loads(packet_path.read_text())
    rows = validate_packet(packet, protocol)
    out = output
    resume = None
    if out.exists():
        if (out/'predictions.json').exists() or not (out/'resume.json').exists():
            raise ValueError('Completed or unrelated output directory; use a new path')
        resume=json.loads((out/'resume.json').read_text())
        if resume['packet_sha256']!=sha(packet_path) or resume['readiness_sha256']!=sha(BUNDLE/'readiness.json') or resume['vectors_sha256']!=sha(out/'vectors.json'):
            raise ValueError('Partial run inputs changed; cannot resume')
    thesis = json.loads((ROOT / 'config/life_health_thesis.json').read_text())
    requests = [llm_request(r, thesis) for r in rows]
    from run_local_llm import load_requests
    # Context validation occurs before any model inference.
    import tempfile
    request_bytes = ''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in requests)
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / 'requests.jsonl';p.write_text(request_bytes);load_requests(p)
    class FrozenOllama(LocalOllama):
        def inspect(self):
            info = super().inspect()
            expected = protocol['qwen_contract']
            if info['digest'].removeprefix('sha256:') != expected['model_digest'].removeprefix('sha256:') or info['ollama_version'] != expected['ollama_version']:
                raise ValueError('Ollama model/runtime differs from frozen protocol; no inference sent')
            return info
    client = FrozenOllama();client.inspect()
    checkpoint = find_model(model_path, protocol['minilm_encoder']['checkpoint_files_sha256'])
    for package, expected in protocol['encoder_runtime']['packages'].items():
        if importlib.metadata.version(package) != expected:
            raise ValueError('Encoder package version changed: ' + package)
    os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', HF_HUB_DISABLE_TELEMETRY='1')
    from sentence_transformers import SentenceTransformer
    if resume:
        cached=json.loads((out/'vectors.json').read_text())
        if cached['ids']!=[r['review_id'] for r in rows]:raise ValueError('Cached vector IDs changed')
        vectors=np.vstack([cached['company_vectors'],cached['thesis_vector']])
    else:
        encoder = SentenceTransformer(str(checkpoint), device='cpu', local_files_only=True, trust_remote_code=False)
        if encoder.max_seq_length != 256:
            raise ValueError('Encoder truncation setting changed')
        vectors = encoder.encode([r['text'] for r in rows] + [thesis['semantic_query']], batch_size=8,
                                 normalize_embeddings=True, show_progress_bar=True)
    tfidf = json.loads((ROOT / 'outputs/local_minilm_2026-10-06/model.json').read_text())
    revision = json.loads((ROOT / 'outputs/description_first_2026-10-09/revision-model.json').read_text())
    head = json.loads((BUNDLE / 'minilm-head.json').read_text())
    predictions = score_vectors(rows, vectors[:-1], vectors[-1], head, tfidf, revision, thesis)
    if resume:
        if (out/'requests.jsonl').read_text()!=request_bytes:raise ValueError('Partial request file changed')
    else:
        out.mkdir(parents=True, exist_ok=False)
        (out / 'requests.jsonl').write_text(request_bytes)
        save(out / 'vectors.json', {'ids': [r['review_id'] for r in rows], 'company_vectors': vectors[:-1].tolist(), 'thesis_vector': vectors[-1].tolist()})
        save(out/'resume.json',{'packet_sha256':sha(packet_path),'readiness_sha256':sha(BUNDLE/'readiness.json'),'vectors_sha256':sha(out/'vectors.json')})
    run_qwen(out / 'requests.jsonl', out / 'qwen', client)
    for i, (p, req) in enumerate(zip(predictions, requests), 1):
        record = strict_json((out / 'qwen' / f'record-{i:03d}.json').read_text())
        p['methods']['qwen_labels'] = qwen_label(record['raw_response'])
        op = operational_prediction(req, record['raw_response'])
        p['methods']['qwen_evidence_checked'] = {'grade': ['low', 'medium', 'high'].index(op['label']) if op['label'] != 'unknown' else -1,
                                                'score': op['score'], 'status': op['output_status']}
    save(out / 'predictions.json', {'protocol_version': protocol['version'], 'packet_sha256': sha(packet_path),
                                  'readiness_sha256': sha(BUNDLE / 'readiness.json'), 'records': predictions})
    save(out / 'manifest.json', {'files_sha256': {str(p.relative_to(out)): sha(p) for p in sorted(out.rglob('*')) if p.is_file()}})
    print('Scoring complete. Keep predictions hidden until human labels are frozen.')


def evaluate(packet_path, prediction_path, labels_path, output):
    protocol, _ = load_setup()
    packet = json.loads(packet_path.read_text());rows = validate_packet(packet, protocol)
    if output.exists():
        raise ValueError('Use a new evaluation output directory')
    predictions = json.loads(prediction_path.read_text())
    if predictions['protocol_version'] != protocol['version'] or predictions['packet_sha256'] != sha(packet_path) or predictions['readiness_sha256'] != sha(BUNDLE / 'readiness.json'):
        raise ValueError('Prediction packet or frozen setup mismatch')
    # Recompute saved outputs and raw-answer parsing before reading human labels.
    folder = prediction_path.parent
    archive = json.loads((folder/'manifest.json').read_text())
    for name, digest in archive['files_sha256'].items():
        local = (folder/name).resolve()
        if not local.is_relative_to(folder.resolve()) or sha(local) != digest:
            raise ValueError('Scoring archive hash mismatch')
    vectors = json.loads((folder/'vectors.json').read_text())
    if vectors['ids'] != [r['review_id'] for r in rows]:
        raise ValueError('Scoring vector IDs changed')
    thesis = json.loads((ROOT/'config/life_health_thesis.json').read_text())
    recomputed = score_vectors(rows,vectors['company_vectors'],vectors['thesis_vector'],
        json.loads((BUNDLE/'minilm-head.json').read_text()),
        json.loads((ROOT/'outputs/local_minilm_2026-10-06/model.json').read_text()),
        json.loads((ROOT/'outputs/description_first_2026-10-09/revision-model.json').read_text()),thesis)
    requests = [llm_request(r,thesis) for r in rows]
    expected_request_bytes = ''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in requests).encode()
    if (folder/'requests.jsonl').read_bytes()!=expected_request_bytes:
        raise ValueError('LLM requests differ from packet')
    contract = strict_json((folder/'qwen/manifest.json').read_text())['contract']
    for key in ['model','model_digest','ollama_version','options','think','format','script_sha256','runner_version']:
        if contract[key] != protocol['qwen_contract'][key]:
            raise ValueError('Qwen contract differs: '+key)
    if contract['request_count'] != len(rows) or contract['requests_sha256'] != hashlib.sha256(expected_request_bytes).hexdigest():
        raise ValueError('Qwen request manifest mismatch')
    for i,(p,req) in enumerate(zip(recomputed,requests),1):
        raw = strict_json((folder/'qwen'/f'record-{i:03d}.json').read_text())
        if raw['request_sha256'] != hashlib.sha256(json.dumps(req,sort_keys=True).encode()).hexdigest():
            raise ValueError('Raw response request identity mismatch')
        op=operational_prediction(req,raw['raw_response'])
        if raw['prediction']!=op:raise ValueError('Changed saved evidence check')
        p['methods']['qwen_labels']=qwen_label(raw['raw_response'])
        p['methods']['qwen_evidence_checked']={'grade':['low','medium','high'].index(op['label']) if op['label']!='unknown' else -1,'score':op['score'],'status':op['output_status']}
    from verify_thesis_similarity import compare
    compare(predictions['records'],recomputed,'fresh_predictions')
    labels = json.loads(labels_path.read_text())
    if labels['packet_sha256'] != sha(packet_path):
        raise ValueError('Labels refer to another packet')
    label_by = {r['review_id']: r for r in labels['records']}
    pred_by = {r['review_id']: r for r in predictions['records']}
    ids = {r['review_id'] for r in rows}
    if len(label_by) != len(rows) or len(pred_by) != len(rows) or set(label_by) != ids or set(pred_by) != ids or len(labels['records']) != len(rows) or len(predictions['records']) != len(rows):
        raise ValueError('Every company needs exactly one label and prediction record')
    for r in rows:
        if label_by[r['review_id']]['company'] != r['company'] or label_by[r['review_id']]['relevance'] not in LABELS:
            raise ValueError('Company or relevance label mismatch')
    known = [r for r in rows if LABELS[label_by[r['review_id']]['relevance']] is not None]
    if not known:
        raise ValueError('No known human labels; no performance can be estimated')
    y = np.array([LABELS[label_by[r['review_id']]['relevance']] for r in known])
    result = {'protocol_version': protocol['version'], 'n': len(rows), 'known_labels': len(known),
              'unknown_excluded': len(rows)-len(known), 'class_counts': np.bincount(y, minlength=3).tolist(),
              'missing_class_warning': set(y.tolist()) != {0,1,2}, 'methods': {}, 'paired_bootstrap_macro_f1_difference_vs_keywords': {}}
    methods = protocol['methods']
    for p in pred_by.values():
        if set(p['methods']) != set(methods):
            raise ValueError('Missing or additional method in predictions')
        for name, v in p['methods'].items():
            if name == 'direct_similarity':
                if v['grade'] is not None:raise ValueError('Similarity has no class prediction')
            elif type(v['grade']) is not int or v['grade'] not in [-1,0,1,2]:
                raise ValueError('Invalid class output')
            if v['score'] is not None and (type(v['score']) not in [int,float] or not math.isfinite(v['score'])):
                raise ValueError('Nonfinite score')
    for method in methods:
        scores = [pred_by[r['review_id']]['methods'][method]['score'] for r in known]
        scores = [-1e9 if s is None else s for s in scores]
        m = {'ranking': [rank_metrics(y.tolist(), scores, k) for k in (10,20)]}
        if method != 'direct_similarity':
            pred = np.array([pred_by[r['review_id']]['methods'][method]['grade'] for r in known])
            m['classification'] = classification(y, pred)
            m['confusion_rows_low_medium_high_columns_low_medium_high_abstain'] = [[int(sum((y==g)&(pred==p))) for p in (0,1,2,-1)] for g in (0,1,2)]
            m['coverage'] = float(np.mean(pred != -1))
            m['subgroups'] = {}
            for category in ['SEC-containing','news-only','description-sourced','description-missing']:
                idx = [i for i,r in enumerate(known) if r['source_group']==category or ('description-sourced' if r['description_sourced'] else 'description-missing')==category]
                m['subgroups'][category] = classification(y[idx], pred[idx]) if idx else {'n':0}
        all_scores = [pred_by[r['review_id']]['methods'][method]['score'] for r in rows]
        all_scores = [-1e9 if s is None else s for s in all_scores]
        m['precision_at_k_unknown_bounds'] = []
        for k in (10,20):
            if len(rows) < k:continue
            lo = [LABELS[label_by[r['review_id']]['relevance']] for r in rows]
            lower = rank_metrics([0 if g is None else g for g in lo], all_scores, k)['precision']
            upper = rank_metrics([1 if g is None else g for g in lo], all_scores, k)['precision']
            m['precision_at_k_unknown_bounds'].append({'k':k,'lower':lower,'upper':upper})
        result['methods'][method] = m
    baseline = np.array([pred_by[r['review_id']]['methods']['keywords']['grade'] for r in known])
    rng = np.random.default_rng(protocol['bootstrap']['seed'])
    samples = rng.integers(0,len(y),size=(protocol['bootstrap']['iterations'],len(y)))
    for method in methods:
        if method in ['keywords','direct_similarity']:continue
        pred = np.array([pred_by[r['review_id']]['methods'][method]['grade'] for r in known])
        diffs = [f1_score(y[ix],pred[ix],labels=[0,1,2],average='macro',zero_division=0)-f1_score(y[ix],baseline[ix],labels=[0,1,2],average='macro',zero_division=0) for ix in samples]
        result['paired_bootstrap_macro_f1_difference_vs_keywords'][method] = np.percentile(diffs,[2.5,97.5]).tolist()
    result['limits'] = 'One reviewer, small equal-source sample, collection and enrichment bias. Recall is within this sample. Bootstrap intervals are descriptive and unstable with few cases; no multiple-comparison superiority claims. Exact quotes are not semantic/factual verification.'
    result['input_sha256'] = {'packet':sha(packet_path),'predictions':sha(prediction_path),'labels':sha(labels_path),'readiness':sha(BUNDLE/'readiness.json')}
    output.mkdir(parents=True,exist_ok=False);save(output/'metrics.json',result)
    print('Evaluation saved. Preserve the first result; do not tune on these labels.')


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='action',required=True)
    s=sub.add_parser('score');s.add_argument('--packet',type=Path,required=True);s.add_argument('--output',type=Path,required=True);s.add_argument('--model',type=Path)
    e=sub.add_parser('evaluate');e.add_argument('--packet',type=Path,required=True);e.add_argument('--predictions',type=Path,required=True);e.add_argument('--labels',type=Path,required=True);e.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    if a.action=='score':score(a.packet,a.output,a.model)
    else:evaluate(a.packet,a.predictions,a.labels,a.output)
