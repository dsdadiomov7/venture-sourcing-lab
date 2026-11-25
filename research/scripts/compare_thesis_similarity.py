"""Offline, ranking-only MiniLM thesis similarity on frozen development data.

Run from the repository root: python research/scripts/compare_thesis_similarity.py
Use --model /path/to/the/original/checkpoint if automatic discovery cannot find it.
No training, downloads, label thresholds, old-output replacement, or deployment.
"""
import argparse
import hashlib
import html
import importlib.metadata
import json
import os
import platform
import sys
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from evaluate_r2_holdout import rank_metrics

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = 'outputs/local_minilm_2026-10-06/'
PINNED = {
    REFERENCE + 'development-dataset.json': '72fbffea876de42c539fbc566e18af4ee490fe61c0623eb060e523005afd2d63',
    REFERENCE + 'predictions.json': 'af3ea6d243d052d7fa1ad4c377dff2feb8d012194aed07c730809f0c8d2aa840',
    REFERENCE + 'metrics.json': 'ecad4f30194339a165279ca9a5eb79cba100f3df13d338e0b63fc37643724c4c',
    'config/life_health_thesis.json': '441ceb722d98b7ae55709df6cea2dc589a90beab889ccd8b4ff1bf83c16f9c9c',
}
METHODS = {
    'frozen_keywords': 'Keywords',
    'inner_selected': 'TF-IDF selection',
    'semantic_embeddings': 'MiniLM + classifier',
    'direct_thesis_similarity': 'Direct thesis similarity',
}


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def load_inputs(root=ROOT):
    values = {}
    for name, expected in PINNED.items():
        path = root / name
        if not path.is_file() or digest(path) != expected:
            raise ValueError('Frozen input missing or changed: ' + name)
        values[name] = json.loads(path.read_text(encoding='utf-8'))
    rows = values[REFERENCE + 'development-dataset.json']['records']
    predictions = values[REFERENCE + 'predictions.json']
    metrics = values[REFERENCE + 'metrics.json']
    by_id = {r['review_id']: r for r in rows}
    known = {r['review_id'] for r in rows if r['grade'] is not None}
    if len(by_id) != 100 or len(rows) != 100 or len(known) != 95:
        raise ValueError('Unexpected development sample')
    if len(predictions) != len(known) or {p['review_id'] for p in predictions} != known:
        raise ValueError('Prediction coverage mismatch')
    for p in predictions:
        r = by_id[p['review_id']]
        if (p['grade'], p['group']) != (r['grade'], r['group']):
            raise ValueError('Labels or identity groups differ')
    for fold in metrics['folds']:
        evaluation = {p['review_id'] for p in predictions if p['outer_fold'] == fold['fold']}
        if evaluation != set(fold['evaluation_ids']):
            raise ValueError('Reference fold mismatch')
        if {by_id[i]['group'] for i in fold['train_ids']} & {by_id[i]['group'] for i in evaluation}:
            raise ValueError('Reference group leakage')
    return rows, predictions, metrics, values['config/life_health_thesis.json']


def checkpoint_matches(path, expected):
    return path.is_dir() and all((path / name).is_file() and digest(path / name) == value
                                 for name, value in expected.items())


def find_model(explicit, expected):
    if explicit is not None:
        path = explicit.expanduser().resolve()
        if not checkpoint_matches(path, expected):
            raise ValueError('Checkpoint differs from the October 6 run. Use the original model directory, including download-revision.txt.')
        return path
    # Local discovery only; never downloads or searches unrelated documents.
    roots = [ROOT.parent, Path.cwd()]
    for desktop in [Path.home() / 'Desktop', Path.home() / 'Downloads']:
        roots.extend(p for p in desktop.glob('venture-sourcing-lab*') if p.is_dir())
    candidates = [Path.home() / '.cache/venture-sourcing-models/minilm']
    for root in dict.fromkeys(roots):
        for base in [root / 'models', root / 'research' / 'models', root / '.models']:
            if base.is_dir():
                candidates.extend(p.parent for p in base.rglob('modules.json'))
    hub = Path.home() / '.cache/huggingface/hub/models--sentence-transformers--all-MiniLM-L6-v2/snapshots'
    if hub.is_dir():
        candidates.extend(p for p in hub.iterdir() if p.is_dir())
    for path in dict.fromkeys(p.resolve() for p in candidates):
        if checkpoint_matches(path, expected):
            return path
    raise ValueError('Original MiniLM checkpoint not found locally. Add --model /absolute/path/to/your/original/MiniLM/folder. No download was attempted.')


def cosine_scores(vectors, query):
    vectors = np.asarray(vectors, dtype=float)
    query = np.asarray(query, dtype=float)
    if vectors.ndim != 2 or query.shape != (vectors.shape[1],):
        raise ValueError('Embedding shape mismatch')
    norms = np.linalg.norm(vectors, axis=1)
    qnorm = np.linalg.norm(query)
    if not np.isfinite(vectors).all() or not np.isfinite(query).all() or np.any(norms == 0) or qnorm == 0:
        raise ValueError('Embedding is zero or non-finite')
    return np.clip((vectors / norms[:, None]) @ (query / qnorm), -1, 1)


def evaluate_scores(rows, predictions, reference, scores):
    if len(scores) != len(rows) or not np.isfinite(scores).all():
        raise ValueError('Exactly one finite similarity score is required per company')
    scores_by_id = {r['review_id']: float(s) for r, s in zip(rows, scores)}
    folds = []
    for frozen_fold in reference['folds']:
        pool = [p for p in predictions if p['outer_fold'] == frozen_fold['fold']]
        grades = [p['grade'] for p in pool]
        methods = {}
        for name in METHODS:
            values = [scores_by_id[p['review_id']] if name == 'direct_thesis_similarity'
                      else p['models'][name]['score'] for p in pool]
            methods[name] = [rank_metrics(grades, values, k) for k in (10, 20)]
            if name != 'direct_thesis_similarity':
                for actual, expected in zip(methods[name], frozen_fold['models'][name]['ranking']):
                    for key in ('precision', 'recall', 'ndcg_exponential_gain'):
                        if actual[key] is None or expected[key] is None:
                            if actual[key] != expected[key]:
                                raise ValueError('Reference metric mismatch')
                        elif abs(actual[key] - expected[key]) > 1e-12:
                            raise ValueError('Reference metric mismatch: ' + name)
        folds.append({'fold': frozen_fold['fold'], 'evaluation_ids': [p['review_id'] for p in pool],
                      'pool': len(pool), 'methods': methods})
    means = {}
    for name in METHODS:
        means[name] = []
        for i, k in enumerate((10, 20)):
            means[name].append({'k': k, **{key: float(np.mean([f['methods'][name][i][key] for f in folds]))
                if all(f['methods'][name][i][key] is not None for f in folds) else None
                for key in ('precision', 'recall', 'ndcg_exponential_gain')}})
    return {'status': 'exploratory_development_not_final_test', 'known_labels': 95, 'unknown_excluded': 5,
            'classification': 'not_applicable_no_label_thresholds_selected',
            'ranking_gains': [0, 1, 3], 'broad_relevance': 'Medium or High',
            'folds': folds, 'descriptive_fold_means': means,
            'note': 'Same three separate development pools, not one global top-30. Ties averaged. No confidence intervals or superiority claim.'}


def render_report(result):
    e = html.escape
    fmt = lambda x: 'Undefined' if x is None else f'{100*x:.1f}%'
    body = []
    for name, values in result['descriptive_fold_means'].items():
        for m in values:
            n = m['ndcg_exponential_gain']
            body.append(f'<tr><th>{e(METHODS[name])}</th><td>{m["k"]}</td><td>{fmt(m["precision"])}</td>'
                        f'<td>{fmt(m["recall"])}</td><td>{"Undefined" if n is None else f"{n:.3f}"}</td></tr>')
    bars = ''.join(f'<div class="barrow"><span>{e(METHODS[name])}</span><div class="track"><div style="width:{100*values[0]["precision"]:.4f}%"></div></div><b>{fmt(values[0]["precision"])}</b></div>'
                   for name, values in result['descriptive_fold_means'].items())
    fold_rows = ''.join(f'<tr><td>{f["fold"]}</td><td>{f["pool"]}</td><td>{e(METHODS[name])}</td><td>{m["k"]}</td><td>{fmt(m["precision"])}</td><td>{fmt(m["recall"])}</td><td>{m["ndcg_exponential_gain"]:.3f}</td></tr>'
                        for f in result['folds'] for name, values in f['methods'].items() for m in values)
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Venture Sourcing Lab · Thesis similarity</title>
<style>body{{font:16px/1.6 system-ui,sans-serif;color:#17202f;background:#f6f7f9;margin:0}}main{{max-width:1050px;margin:auto;padding:40px 24px}}h1{{font-size:clamp(30px,5vw,48px);line-height:1.1;letter-spacing:-1.5px}}h2{{font-size:22px}}.eyebrow{{color:#295ee8;font-weight:700}}section{{background:white;border:1px solid #e2e6ec;border-radius:18px;padding:24px;margin:20px 0}}.muted{{color:#536176}}.table{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;font-size:14px}}th,td{{padding:12px;text-align:left;border-bottom:1px solid #e2e6ec}}.barrow{{display:grid;grid-template-columns:180px 1fr 64px;gap:16px;align-items:center;margin:16px 0}}.track{{background:#eef1f7;border-radius:6px}}.track div{{height:20px;border-radius:6px;background:#295ee8}}@media(max-width:600px){{.barrow{{grid-template-columns:130px 1fr 55px;gap:8px;font-size:13px}}}}@media print{{body{{background:white}}main{{padding:0}}section{{break-inside:avoid}}}}</style>
<main><p class="eyebrow">VENTURE SOURCING LAB · DEVELOPMENT STUDY</p><h1>Does matching the thesis<br>improve company ranking?</h1><p class="muted">100 reviewed companies · 95 known labels · 5 Unknown excluded · One reviewer</p>
<section><h2>What we compared</h2><p>Direct similarity embeds the unchanged investment thesis and each company's frozen source text, then ranks by cosine similarity. It does not learn from relevance labels. The MiniLM classifier uses the same encoder but learns a classification rule from labels inside its training folds.</p><p><strong>Development evidence only.</strong> The thesis and data were previously inspected. This is a new exploratory comparison, not an untouched test or proof of general superiority.</p></section>
<section><h2>Relevant companies in the top 10</h2><p class="muted">Mean Precision@10 across three separate evaluation pools. Full 0–100% scale; Medium and High count as relevant.</p>{bars}</section>
<section><h2>Ranking results</h2><div class="table"><table><thead><tr><th>Method</th><th>K</th><th>Precision@K</th><th>Recall@K</th><th>NDCG@K</th></tr></thead><tbody>{''.join(body)}</tbody></table></div><p>Precision: how many top-K companies were relevant. Recall: how many relevant companies in that pool appeared in the top K. NDCG: whether stronger matches appeared earlier, with Low/Medium/High gains of 0/1/3.</p><p class="muted">These are unweighted fold means, with ties averaged. They are not one global top-30 ranking. Cosine scores are not probabilities; classification F1 is not reported because this method has no Low/Medium/High thresholds.</p></section>
<section><h2>Variation across folds</h2><div class="table"><table><thead><tr><th>Fold</th><th>Pool</th><th>Method</th><th>K</th><th>Precision</th><th>Recall</th><th>NDCG</th></tr></thead><tbody>{fold_rows}</tbody></table></div></section>
<section><h2>What these results cannot establish</h2><p>One reviewer, a small enriched sample, missing descriptions, provisional company identities, and previously inspected labels limit generalization. Recall is within these pools, not market-wide. Similarity does not verify facts or financing eligibility. Source wording—including negation in the thesis—may affect semantic matching. No encoder fine-tuning, threshold tuning, funding verification, or time-savings study is implied.</p><p>The actual live search has not changed. Before final testing, freeze any revised protocol and use previously unseen companies. The separate Qwen comparison remains in the existing research report.</p></section></main></html>'''


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--model', type=Path)
    p.add_argument('--output', type=Path)
    p.add_argument('--check', action='store_true', help='Validate inputs and checkpoint; do not score companies')
    args = p.parse_args()
    rows, predictions, reference, thesis = load_inputs()
    expected = reference['model_details']['semantic_embeddings']['checkpoint_files_sha256']
    model_path = find_model(args.model, expected)
    # Fail offline even if the runtime tries a remote lookup. Never trust checkpoint code.
    os.environ['HF_HUB_OFFLINE'] = '1'
    os.environ['TRANSFORMERS_OFFLINE'] = '1'
    os.environ['HF_HUB_DISABLE_TELEMETRY'] = '1'
    from sentence_transformers import SentenceTransformer
    if args.check:
        print('Ready: frozen 100-company inputs and original MiniLM checkpoint verified. No inference run.')
        return
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    out = args.output or ROOT / 'outputs' / ('thesis-similarity-' + stamp)
    archive = out.with_suffix('.zip')
    if out.exists() or archive.exists():
        raise ValueError('Output folder or ZIP already exists. Choose a new --output path.')
    started = time.perf_counter()
    print('Loading the verified local MiniLM checkpoint on CPU...', flush=True)
    encoder = SentenceTransformer(str(model_path), device='cpu', local_files_only=True, trust_remote_code=False)
    source_texts = [r['text'] for r in rows]  # Exact frozen strings; no labels or review notes.
    texts = source_texts + [thesis['semantic_query']]
    vectors = np.asarray(encoder.encode(texts, batch_size=8, normalize_embeddings=True, show_progress_bar=True))
    if vectors.shape != (101, 384):
        raise ValueError('Unexpected MiniLM embedding shape')
    scores = cosine_scores(vectors[:-1], vectors[-1])
    elapsed = time.perf_counter() - started
    result = evaluate_scores(rows, predictions, reference, scores)
    versions = {name: importlib.metadata.version(name) for name in ('numpy', 'scikit-learn', 'sentence-transformers', 'torch', 'transformers')}
    result['provenance'] = {'run_at_utc': datetime.now(timezone.utc).isoformat(), 'inputs_sha256': PINNED,
        'script_sha256': digest(Path(__file__)), 'ranking_helper_sha256': digest(ROOT / 'scripts/evaluate_r2_holdout.py'),
        'checkpoint_files_sha256': expected, 'thesis': thesis['semantic_query'],
        'thesis_sha256': hashlib.sha256(thesis['semantic_query'].encode()).hexdigest(),
        'python': platform.python_version(), 'platform': platform.platform(), 'packages': versions,
        'device': 'cpu', 'batch_size': 8, 'max_sequence_length': encoder.max_seq_length,
        'model_loading_and_encoding_seconds': elapsed, 'inference_api_cost_usd': 0,
        'cost_note': 'Local inference; electricity, hardware and analyst time not measured.'}
    out.mkdir(parents=True, exist_ok=False)
    save(out / 'metrics.json', result)
    fold_by_id = {p['review_id']: p['outer_fold'] for p in predictions}
    save(out / 'scores.json', [{'review_id': r['review_id'], 'company': r['company'], 'grade': r['grade'],
        'outer_fold': fold_by_id.get(r['review_id']), 'source_text_sha256': hashlib.sha256(r['text'].encode()).hexdigest(),
        'cosine_similarity': float(s), 'description_sourced': r['description_sourced'], 'source_group': r['source_group']}
        for r, s in zip(rows, scores)])
    save(out / 'embeddings.json', {'ids': [r['review_id'] for r in rows], 'company_vectors': vectors[:-1].tolist(),
                                  'thesis_vector': vectors[-1].tolist()})
    (out / 'report.html').write_text(render_report(result), encoding='utf-8')
    save(out / 'manifest.json', {'files_sha256': {f.name: digest(f) for f in sorted(out.iterdir()) if f.is_file()},
                               'status': result['status']})
    with zipfile.ZipFile(archive, 'x', zipfile.ZIP_DEFLATED) as z:
        for f in sorted(out.iterdir()):
            z.write(f, f.name)
    print(f'Finished. Visual report: {out / "report.html"}\nUpload this results ZIP: {archive}')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, FileNotFoundError, ModuleNotFoundError) as exc:
        print(f'Cannot run comparison: {exc}', file=sys.stderr)
        sys.exit(2)
