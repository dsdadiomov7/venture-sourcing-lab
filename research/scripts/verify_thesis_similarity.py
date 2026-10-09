"""Verify a thesis-similarity ZIP or archived results directory without encoder inference."""
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

import numpy as np

from compare_thesis_similarity import ROOT, PINNED, cosine_scores, evaluate_scores, load_inputs

FILES = {'embeddings.json', 'manifest.json', 'metrics.json', 'report.html', 'scores.json'}
RUNNER_SHA256 = '213c4cbca60718d574b7463745cec9dd5aa82cc264431bac240be516b757aa2a'
HELPER_SHA256 = '552bfef948e7497c2f6cb9a894c0f7ca8ed9d2283edb63de1a7d2941dbe4119c'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def compare(actual, expected, name='metrics'):
    if isinstance(expected, dict):
        if not isinstance(actual, dict) or set(actual) != set(expected):
            raise ValueError('Different keys: ' + name)
        for key in expected:
            compare(actual[key], expected[key], name + '.' + key)
    elif isinstance(expected, list):
        if not isinstance(actual, list) or len(actual) != len(expected):
            raise ValueError('Different list: ' + name)
        for i, (a, b) in enumerate(zip(actual, expected)):
            compare(a, b, name + '.' + str(i))
    elif isinstance(expected, float):
        if not isinstance(actual, (float, int)) or not np.isfinite(actual) or abs(actual - expected) > 1e-12:
            raise ValueError('Numeric mismatch: ' + name)
    elif actual != expected:
        raise ValueError('Mismatch: ' + name)


def read_run(path):
    if path.is_dir():
        data = {name: (path / name).read_bytes() for name in FILES - {'embeddings.json'}}
        # Compact storage is lossless. Reconstruct the exact uploaded JSON bytes.
        e = json.loads((path / 'embeddings.compact.json').read_text())
        data['embeddings.json'] = (json.dumps(e, ensure_ascii=False, indent=2, allow_nan=False) + '\n').encode()
        return data
    with zipfile.ZipFile(path) as z:
        entries = z.infolist()
        if len(entries) != len(FILES) or {i.filename for i in entries} != FILES:
            raise ValueError('Unexpected or duplicate ZIP entries')
        if sum(i.file_size for i in entries) > 5_000_000:
            raise ValueError('Unexpected ZIP expansion size')
        return {name: z.read(name) for name in FILES}


def verify(path):
    files = read_run(path)
    manifest = json.loads(files['manifest.json'])
    expected_hashes = {name: sha(files[name]) for name in sorted(FILES - {'manifest.json'})}
    if manifest != {'files_sha256': expected_hashes, 'status': 'exploratory_development_not_final_test'}:
        raise ValueError('Uploaded manifest/hash mismatch')
    rows, predictions, reference, thesis = load_inputs()
    m, e, scores = [json.loads(files[name]) for name in ('metrics.json', 'embeddings.json', 'scores.json')]
    prov = m['provenance']
    expected_prov = {'inputs_sha256': PINNED, 'script_sha256': RUNNER_SHA256,
        'ranking_helper_sha256': HELPER_SHA256,
        'checkpoint_files_sha256': reference['model_details']['semantic_embeddings']['checkpoint_files_sha256'],
        'thesis': thesis['semantic_query'], 'thesis_sha256': sha(thesis['semantic_query'].encode()),
        'device': 'cpu', 'batch_size': 8, 'max_sequence_length': 256, 'inference_api_cost_usd': 0}
    for key, value in expected_prov.items():
        compare(prov[key], value, 'provenance.' + key)
    if sha((ROOT / 'scripts/evaluate_r2_holdout.py').read_bytes()) != HELPER_SHA256:
        raise ValueError('Local ranking helper changed')
    if e['ids'] != [r['review_id'] for r in rows]:
        raise ValueError('Vector identities/order differ')
    vectors = np.asarray(e['company_vectors'], dtype=float)
    query = np.asarray(e['thesis_vector'], dtype=float)
    if vectors.shape != (100, 384) or query.shape != (384,):
        raise ValueError('Incorrect vector dimensions')
    np.testing.assert_allclose(np.linalg.norm(vectors, axis=1), 1, atol=1e-6, rtol=0)
    np.testing.assert_allclose(np.linalg.norm(query), 1, atol=1e-6, rtol=0)
    recalculated = cosine_scores(vectors, query)
    fold_ids = {p['review_id']: p['outer_fold'] for p in predictions}
    expected_scores = [{'review_id': r['review_id'], 'company': r['company'], 'grade': r['grade'],
        'outer_fold': fold_ids.get(r['review_id']), 'source_text_sha256': sha(r['text'].encode()),
        'cosine_similarity': float(s), 'description_sourced': r['description_sourced'], 'source_group': r['source_group']}
        for r, s in zip(rows, recalculated)]
    compare(scores, expected_scores, 'scores')
    result = evaluate_scores(rows, predictions, reference, recalculated)
    compare({k: v for k, v in m.items() if k != 'provenance'}, result)
    return {'verified': True, 'known_labels': 95, 'unknown_excluded': 5, 'company_vectors_checked': 100,
        'dimension': 384, 'cosine_scores_and_all_ranking_metrics_recomputed': True,
        'absolute_numeric_tolerance': 1e-12, 'input_and_model_provenance_match': True,
        'files_sha256': {name: sha(files[name]) for name in sorted(FILES)},
        'limits': 'Checks saved vectors, labels, scores and declared provenance; does not independently rerun the encoder, verify source facts or provide held-out performance.'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('run', type=Path)
    p.add_argument('--output', type=Path)
    args = p.parse_args()
    if args.output and args.output.exists():
        raise ValueError('Use a new verification output path')
    result = verify(args.run)
    text = json.dumps(result, indent=2) + '\n'
    if args.output:
        args.output.write_text(text)
    print(text)


if __name__ == '__main__':
    main()
