"""One exploratory text-policy revision, evaluated on the frozen development folds.

python research/scripts/evaluate_description_first.py --output research/outputs/description_first_2026-10-09
No network, model downloads, inference APIs, label changes or deployment.
"""
import argparse
from collections import Counter
import hashlib
import html
import json
import platform
import time
import warnings
from pathlib import Path

import numpy as np
import sklearn
from sklearn.exceptions import ConvergenceWarning

from compare_development import (ROOT, classification, parameter_summary, portable_export,
                                 portable_predict, rank_metrics, search_model, split_indices)
from compare_thesis_similarity import load_inputs, PINNED


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, allow_nan=False) + '\n')


def revised_text(row):
    description = row['features'].get('product_description', '')
    if row['description_sourced'] and description.strip():
        return '\n'.join(row['features'].get(field, '') for field in ('industry', 'product_description')
                         if row['features'].get(field, '').strip())
    return row['text']


def prediction_metrics(rows, grades, probabilities, folds):
    pred = probabilities.argmax(axis=1)
    scores = probabilities @ np.asarray([0, 1, 3])
    result = {'classification': classification(grades, pred), 'folds': []}
    for fold, (_, test) in enumerate(folds, 1):
        result['folds'].append({'fold': fold, 'classification': classification(grades[test], pred[test]),
            'ranking': [rank_metrics(grades[test].tolist(), scores[test].tolist(), k) for k in (10, 20)]})
    result['mean_ranking'] = [{
        'k': k, **{key: float(np.mean([f['ranking'][i][key] for f in result['folds']]))
            if all(f['ranking'][i][key] is not None for f in result['folds']) else None
            for key in ('precision', 'recall', 'ndcg_exponential_gain')}
        } for i, k in enumerate((10, 20))]
    result['subgroups'] = {}
    for category in ('R1', 'R2', 'SEC-containing', 'news-only', 'description-sourced', 'description-missing'):
        indices = [i for i, row in enumerate(rows) if row['batch'] == category or row['source_group'] == category
                   or ('description-sourced' if row['description_sourced'] else 'description-missing') == category]
        result['subgroups'][category] = classification(grades[indices], pred[indices]) if indices else {'n': 0}
    return result


def fit_policy(texts, y, groups, config, folds, *, capture_model=False):
    probabilities = np.full((len(y), 3), np.nan)
    selections = []
    for fold, (train, test) in enumerate(folds, 1):
        inner = split_indices(texts[train], y[train], groups[train], config['inner_folds'], config['seed'] + fold)
        search = search_model('inner_selected', config, inner)
        search.fit(texts[train], y[train])
        if list(search.classes_) != [0, 1, 2]:
            raise ValueError('Class order changed')
        probabilities[test] = search.predict_proba(texts[test])
        selections.append({'fold': fold, 'selected': parameter_summary(search.best_estimator_),
                           'inner_macro_f1': float(search.best_score_)})
        print(f'{"Revision" if capture_model else "Original"} fold {fold}/3 complete', flush=True)
    if not np.isfinite(probabilities).all():
        raise ValueError('Missing fold predictions')
    final = None
    if capture_model:
        inner = split_indices(texts, y, groups, config['inner_folds'], config['seed'] + 100)
        search = search_model('inner_selected', config, inner)
        search.fit(texts, y)
        final = search.best_estimator_
    return probabilities, selections, final


def report_html(result, errors):
    e = html.escape
    pct = lambda x: 'Undefined' if x is None else f'{100*x:.1f}%'
    table, bars, matrices = [], [], []
    for key, label in [('original', 'Original TF-IDF'), ('description_first', 'Description first')]:
        m = result['models'][key]
        c, b, r = m['classification'], m['classification']['broad_relevance'], m['mean_ranking'][0]
        table.append(f'<tr><th>{label}</th><td>{pct(c["macro_f1"])}</td><td>{pct(b["precision"]["value"])}</td><td>{pct(b["recall"]["value"])}</td><td>{pct(b["f1"])}</td><td>{pct(r["precision"])}</td><td>{r["ndcg_exponential_gain"]:.3f}</td></tr>')
        bars.append(f'<div class="bar"><span>{label}</span><div class="track"><div style="width:{100*c["macro_f1"]:.3f}%"></div></div><b>{pct(c["macro_f1"])}</b></div>')
        cells = ''.join('<tr><th>' + name + '</th>' + ''.join(f'<td>{n}</td>' for n in values) + '</tr>'
                        for name, values in zip(['Low', 'Medium', 'High'], c['confusion_rows_actual_columns_predicted']))
        matrices.append(f'<div><h3>{label}</h3><table><thead><tr><th>Actual ↓ / Predicted →</th><th>Low</th><th>Medium</th><th>High</th></tr></thead><tbody>{cells}</tbody></table></div>')
    cases = []
    for row in errors['examples']:
        cases.append(f'<tr><th>{e(row["company"])}</th><td>{row["actual_label"]}</td><td>{row["original_label"]} → {row["revision_label"]}</td><td>{e(row["observation"])}</td></tr>')
    action = ('Retain the original candidate. This revision did not improve the primary metric.'
              if result['decision'] == 'reject_revision_retain_original' else
              'The revision improved the development primary metric. Treat it as a candidate for fresh testing, with the tradeoffs below.')
    return f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Venture Sourcing Lab · Development revision</title>
<style>body{{margin:0;background:#f6f7f9;color:#17202f;font:16px/1.6 system-ui,sans-serif}}main{{max-width:1120px;margin:auto;padding:36px 24px}}h1{{font-size:clamp(30px,5vw,46px);line-height:1.15;letter-spacing:-1px}}h2{{font-size:23px}}section{{background:white;border:1px solid #e2e6ec;border-radius:18px;padding:24px;margin:22px 0}}.eyebrow{{color:#295ee8;font-weight:700}}.muted{{color:#536176}}.scroll{{overflow-x:auto}}table{{width:100%;border-collapse:collapse;font-size:14px}}th,td{{padding:12px;text-align:left;vertical-align:top;border-bottom:1px solid #e2e6ec}}.grid{{display:grid;grid-template-columns:1fr 1fr;gap:24px}}.bar{{display:grid;grid-template-columns:160px 1fr 65px;gap:12px;margin:18px 0;align-items:center}}.track{{background:#eef1f7;border-radius:6px}}.track div{{height:22px;background:#295ee8;border-radius:6px}}@media(max-width:750px){{.grid{{grid-template-columns:1fr}}.bar{{grid-template-columns:120px 1fr 55px;font-size:13px}}}}@media print{{body{{background:white}}section{{break-inside:avoid}}main{{padding:0}}}}</style>
<main><p class="eyebrow">VENTURE SOURCING LAB · ONE DOCUMENTED REVISION</p><h1>Does focusing on the business<br>description improve relevance?</h1><p class="muted">100 reviewed companies · 95 known labels · 5 Unknown excluded · One reviewer · October 9, 2026</p>
<section><h2>What the mistakes suggested</h2><p>The original TF-IDF procedure correctly classified only 2 of 22 Medium companies. Some false positives contain incidental insurance or AI terms in financing headlines; other disagreements have sparse business evidence or reflect a broader human judgment than the written thesis alone supports.</p><p>We kept every label unchanged, including Numerant = Medium. These observations identify questions and possible causes; they do not prove a causal explanation or establish that the human labels are wrong.</p></section>
<section><h2>One change, same evaluation</h2><p>When a sourced company description exists, use that description and the SEC industry field without the headline. Otherwise keep the original text. No new information or label edits. The same three outer/three inner company-grouped folds choose TF-IDF features and regularization, fitting vocabulary and IDF only on training rows.</p><p><strong>Exploratory development results.</strong> The revision was designed after inspecting development errors. Nested folds do not remove that research-history dependence. No final-test companies were used.</p></section>
<section><h2>Primary outcome: three-class macro F1</h2>{''.join(bars)}<p><strong>{action}</strong></p><p>Macro F1 gives Low, Medium and High equal importance. Bars use a 0–100% scale. No significance claim is made.</p></section>
<section><h2>Benefits and tradeoffs</h2><div class="scroll"><table><thead><tr><th>Method</th><th>Macro F1</th><th>Broad precision</th><th>Broad recall</th><th>Broad F1</th><th>Precision@10</th><th>NDCG@10</th></tr></thead><tbody>{''.join(table)}</tbody></table></div><p>Broad relevance combines Medium and High. Precision: correct recommendations; recall: relevant companies found within this reviewed sample. Ranking values are means over three separate pools, not a global top-30. NDCG rewards High above Medium with gains 0/1/3.</p></section>
<section><h2>Where the classes get confused</h2><div class="grid">{''.join(matrices)}</div><p class="muted">Rows are human labels; columns are model predictions. Diagonal cells are exact matches.</p></section>
<section><h2>Examples to explain the findings</h2><div class="scroll"><table><thead><tr><th>Company</th><th>Your label</th><th>Original → revision</th><th>Observation from frozen evidence</th></tr></thead><tbody>{''.join(cases)}</tbody></table></div><p class="muted">Examples were selected during initial error analysis, before fitting the revision. Source links and complete input text are in error-analysis.json. Labels are judgments, not independently verified company facts.</p></section>
<section><h2>What remains</h2><p>Investigate evidence coverage and rubric clarity without retroactively changing this evaluation. Additional human labels, a frozen fresh-test protocol and verified scoring adapter, source-fact and duplicate audits, and measured analyst review time remain separate work. The website ranking has not changed. SEC amounts sold are not confirmed round sizes or evidence of an open raise.</p></section></main></html>'''


EXAMPLES = {
    'R2-003': 'The headline concerns client-fund insurance coverage; the description identifies a trading brokerage. Relevance and whether this is a venture financing event are separate questions.',
    'company:f0ec117e0e50f9e8': 'The headline concerns a price-target change for Hartford; the description identifies a financial-services firm. The original model treated the record as High.',
    'R2-047': 'The description explicitly mentions payer requirements and claim checking, but the original model predicted Low.',
    'R2-012': 'No sourced business description was available to the model. The human Medium label is preserved; text alone cannot explain its rationale.',
    'R2-015': 'The description discusses consumer microbiome testing; the human label is High. The supplied text does not explicitly establish an insurer workflow.',
    'R2-023': 'The supplied text emphasizes housing and healthcare-provider operations, while the human label is Medium. This illustrates the Medium/High boundary.',
    'R2-001': 'The description targets construction contractors. The original model predicted High despite the human Low label.',
}


def run(out):
    if out.exists():
        raise ValueError('Output directory exists; keep previous experiments unchanged')
    rows, reference_predictions, reference_metrics, _ = load_inputs()
    known = [r for r in rows if r['grade'] is not None]
    config_path = ROOT / 'config/development_2026-10-06.json'
    revision_path = ROOT / 'config/description_first_2026-10-09.json'
    config = json.loads(config_path.read_text())
    revision = json.loads(revision_path.read_text())
    revision_hash = sha(revision_path)
    x = np.asarray([r['text'] for r in known])
    changed = np.asarray([revised_text(r) for r in known])
    y = np.asarray([r['grade'] for r in known])
    groups = np.asarray([r['group'] for r in known])
    folds = split_indices(x, y, groups, config['outer_folds'], config['seed'])
    by_id = {p['review_id']: p for p in reference_predictions}
    for fold, (train, test) in enumerate(folds, 1):
        if set(known[i]['review_id'] for i in test) != set(reference_metrics['folds'][fold - 1]['evaluation_ids']):
            raise ValueError('Reference outer folds changed')
        if {groups[i] for i in train} & {groups[i] for i in test}:
            raise ValueError('Group leakage')
    start = time.perf_counter()
    with warnings.catch_warnings():
        warnings.simplefilter('error', ConvergenceWarning)
        old, old_selections, _ = fit_policy(x, y, groups, config, folds)
        expected = np.asarray([by_id[r['review_id']]['models']['inner_selected']['probabilities'] for r in known])
        np.testing.assert_allclose(old, expected, atol=1e-10, rtol=0,
                                   err_msg='Original probabilities must reproduce before testing revision')
        new, selections, model = fit_policy(changed, y, groups, config, folds, capture_model=True)
    if sha(revision_path) != revision_hash:
        raise ValueError('Revision protocol changed while fitting')
    before = prediction_metrics(known, y, old, folds)
    after = prediction_metrics(known, y, new, folds)
    delta = after['classification']['macro_f1'] - before['classification']['macro_f1']
    decision = 'candidate_improved_development_needs_fresh_test' if delta > 0 else 'reject_revision_retain_original'
    result = {'status': revision['status'], 'known_labels': len(known), 'unknown_excluded': len(rows) - len(known),
        'changed_known_inputs': int(sum(x != changed)), 'changed_all_inputs': sum(revised_text(r) != r['text'] for r in rows),
        'primary_metric': revision['primary_metric'], 'delta_macro_f1': delta, 'decision': decision,
        'original_probabilities_reproduced_atol': 1e-10,
        'models': {'original': before, 'description_first': after},
        'selections': {'original': old_selections, 'description_first': selections},
        'provenance': {'input_sha256': PINNED, 'revision_protocol_sha256': revision_hash,
            'original_config_sha256': sha(config_path), 'script_sha256': sha(Path(__file__)),
            'dependencies_sha256': {name: sha(ROOT / 'scripts' / name) for name in
                ['compare_development.py', 'compare_thesis_similarity.py', 'evaluate_r1_calibration.py', 'evaluate_r2_holdout.py']},
            'python': platform.python_version(), 'sklearn': sklearn.__version__, 'numpy': np.__version__,
            'training_and_evaluation_seconds': time.perf_counter() - start, 'paid_api_calls': 0}}
    pred_rows, error_rows = [], []
    for i, row in enumerate(known):
        original_grade, revised_grade = int(old[i].argmax()), int(new[i].argmax())
        entry = {'review_id': row['review_id'], 'company': row['company'], 'group': row['group'], 'grade': int(y[i]),
            'outer_fold': by_id[row['review_id']]['outer_fold'], 'original': {'grade': original_grade, 'probabilities': old[i].tolist(), 'score': float(old[i] @ [0, 1, 3])},
            'description_first': {'grade': revised_grade, 'probabilities': new[i].tolist(), 'score': float(new[i] @ [0, 1, 3])}}
        pred_rows.append(entry)
        if original_grade != row['grade'] or revised_grade != row['grade']:
            error_rows.append({**entry, 'description_sourced': row['description_sourced'],
                'source_group': row['source_group'], 'original_text': row['text'], 'revision_text': revised_text(row),
                'description_url': row['description_url'], 'source_urls': row['source_urls']})
    names = ['Low', 'Medium', 'High']
    by_prediction = {r['review_id']: r for r in pred_rows}
    examples = []
    for rid, note in EXAMPLES.items():
        p = by_prediction[rid]
        examples.append({'review_id': rid, 'company': p['company'], 'actual_label': names[p['grade']],
            'original_label': names[p['original']['grade']], 'revision_label': names[p['description_first']['grade']],
            'observation': note})
    originals = [p['original']['grade'] != p['grade'] for p in pred_rows]
    revisions = [p['description_first']['grade'] != p['grade'] for p in pred_rows]
    errors = {'status': 'descriptive_error_analysis_not_relabeling_or_factual_audit',
        'original_exact_errors': sum(originals), 'revision_exact_errors': sum(revisions),
        'fixed_original_errors': sum(a and not b for a, b in zip(originals, revisions)),
        'introduced_errors': sum(not a and b for a, b in zip(originals, revisions)),
        'all_disagreements': error_rows, 'examples': examples,
        'original_other_model_confusions': {name: reference_metrics['models'][name]['classification']['confusion_rows_actual_columns_predicted']
                                            for name in ['frozen_keywords', 'semantic_embeddings']},
        'limits': 'Potential error causes are hypotheses from frozen text, not verified causal explanations. All labels unchanged; no additional data collection or final-test use.'}
    portable = portable_export(model, [r['review_id'] for r in known], config)
    portable.update(status='development_revision_not_deployed', text_policy=revision['single_change'],
                    revision_protocol=revision['version'], selection_decision=decision)
    np.testing.assert_allclose(portable_predict(portable, changed), model.predict_proba(changed), atol=1e-12, rtol=0)
    out.mkdir(parents=True, exist_ok=False)
    save(out / 'metrics.json', result)
    save(out / 'predictions.json', pred_rows)
    save(out / 'error-analysis.json', errors)
    save(out / 'revision-model.json', portable)
    save(out / 'protocol.json', revision)
    (out / 'report.html').write_text(report_html(result, errors))
    save(out / 'manifest.json', {'files_sha256': {p.name: sha(p) for p in sorted(out.iterdir()) if p.is_file()}})
    print(json.dumps({'original_macro_f1': before['classification']['macro_f1'], 'revision_macro_f1': after['classification']['macro_f1'],
                      'decision': decision, 'output': str(out)}, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    run(parser.parse_args().output)
