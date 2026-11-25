"""Build a descriptive report from an already verified, frozen evaluation.

This script performs no inference or training. Its report uses the submitted
metrics, after comparing them with a separate recomputation of the frozen adapter.
Matplotlib is needed only to build the report figure.
"""
import argparse
import base64
from collections import Counter
import hashlib
import html
import io
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

NAMES = {
    'description_first': 'Description-first classifier',
    'tfidf': 'Original TF-IDF classifier',
    'minilm_classifier': 'MiniLM + trained classifier',
    'keywords': 'Keyword rules',
    'qwen_labels': 'Local Qwen: labels only',
    'qwen_evidence_checked': 'Local Qwen: evidence checked',
    'direct_similarity': 'Direct thesis similarity',
}
ORDER = list(NAMES)


def read(path):
    return json.loads(path.read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compare(a, b, path='', differences=None):
    if differences is None:
        differences = []
    if isinstance(a, dict):
        assert isinstance(b, dict) and set(a) == set(b), path
        for key in a:
            compare(a[key], b[key], path + '/' + key, differences)
    elif isinstance(a, list):
        assert isinstance(b, list) and len(a) == len(b), path
        for i, (x, y) in enumerate(zip(a, b)):
            compare(x, y, path + '/' + str(i), differences)
    elif a != b:
        assert isinstance(a, (int, float)) and isinstance(b, (int, float)) and math.isclose(a, b, rel_tol=0, abs_tol=1e-12), path
        differences.append({'path': path, 'submitted': a, 'recomputed': b, 'absolute_difference': abs(a-b)})
    return differences


def percentage(value):
    return 'n/a' if value is None else f'{100*value:.1f}%'


def number(value):
    return 'n/a' if value is None else f'{value:.3f}'


def table(headers, rows):
    esc = lambda x: html.escape(str(x))
    return '<table><thead><tr>' + ''.join('<th>'+esc(h)+'</th>' for h in headers) + '</tr></thead><tbody>' + ''.join('<tr>'+''.join('<td>'+esc(v)+'</td>' for v in row)+'</tr>' for row in rows) + '</tbody></table>'


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--received-root', type=Path, required=True)
    p.add_argument('--recomputed-metrics', type=Path, required=True)
    p.add_argument('--archive', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--preview', type=Path, help='Optional temporary PNG for visual inspection')
    args = p.parse_args()
    root = args.received_root / 'research/outputs'
    score = root / 'fresh_scoring_2026-10-11_ollama0402'
    metrics_path = root / 'fresh_evaluation_2026-10-11_ollama0402/metrics.json'
    m = read(metrics_path)
    differences = compare(m, read(args.recomputed_metrics))
    packet_path = root / 'final_review_2026-10-09/review-packet.json'
    label_path = root / 'final_review_labels_2026-10-11/labels.json'
    rows = read(packet_path)['records']
    by_id = {r['review_id']: r for r in rows}
    labels = {r['review_id']: r['relevance'] for r in read(label_path)['records']}
    predictions = {r['review_id']: r for r in read(score/'predictions.json')['records']}
    requests = {r['id']: json.loads(r['messages'][1]['content'])['source_text'] for r in map(json.loads, (score/'requests.jsonl').read_text().splitlines())}
    evidence_failures = []
    raw_counts = Counter()
    for path in sorted((score/'qwen').glob('record-*.json')):
        record = read(path)
        answer = json.loads(record['raw_response']['message']['content'])
        raw_counts[answer['label']] += 1
        if record['prediction']['output_status'] != 'valid':
            rid = record['prediction']['id']
            evidence = answer['evidence']
            source = requests[rid]
            if len(evidence.split()) > 20:
                category = 'Quote longer than 20 words'
            elif ' '.join(evidence.split()) in ' '.join(source.split()):
                category = 'Whitespace-only quote mismatch'
            else:
                category = 'Unsupported added insurance claim'
            evidence_failures.append({'review_id': rid, 'company': by_id[rid]['company'],
                'category': category, 'raw_label': answer['label'], 'human_relevance': labels[rid],
                'evidence': evidence, 'frozen_source_text': source, 'word_count': len(evidence.split())})
    method_rows, compact = [], []
    for name in ORDER:
        method = m['methods'][name]
        c = method.get('classification', {})
        broad = c.get('broad_relevance', {})
        precision = broad.get('precision', {}).get('value')
        recall = broad.get('recall', {}).get('value')
        rank = method['ranking'][0]
        method_rows.append([NAMES[name], percentage(precision), percentage(recall),
            number(c.get('macro_f1')), percentage(rank['precision']), number(rank['ndcg_exponential_gain']), percentage(method.get('coverage'))])
        compact.append({'method': name, 'display_name': NAMES[name], 'relevance_precision': precision,
            'relevance_recall': recall, 'three_class_macro_f1': c.get('macro_f1'),
            'precision_at_10': rank['precision'], 'ndcg_at_10': rank['ndcg_exponential_gain'],
            'coverage_known_labels': method.get('coverage'), 'ranking_at_20': method['ranking'][1],
            'unknown_bounds': method['precision_at_k_unknown_bounds']})
    known = [r for r in rows if labels[r['review_id']] != 'Unknown']
    ranked = sorted(known, key=lambda r: predictions[r['review_id']]['methods']['description_first']['score'], reverse=True)
    grades = {-1:'Abstain', 0:'Low', 1:'Medium', 2:'High'}
    top_rows = [[i, r['company'], labels[r['review_id']], grades[predictions[r['review_id']]['methods']['description_first']['grade']], r['source_group']] for i, r in enumerate(ranked[:10], 1)]
    failure_counts = dict(Counter(f['category'] for f in evidence_failures))
    out = args.output
    out.mkdir(parents=True, exist_ok=False)
    verification = {
        'status': 'verified_with_numeric_tolerance', 'absolute_tolerance': 1e-12,
        'archive_library_file_id': 'libfile_e8f981b9e64081918aa7e2e2bbbfebd5',
        'archive_sha256': sha(args.archive), 'submitted_metrics_sha256': sha(metrics_path),
        'packet_sha256': sha(packet_path), 'labels_sha256': sha(label_path),
        'predictions_sha256': sha(score/'predictions.json'),
        'protocol_version': m['protocol_version'], 'ollama_version': '0.40.2',
        'verified': ['Pinned local model/configuration/code file hashes', 'Original frozen packet and human labels',
                     'Every scoring archive hash, request hash and raw-answer parsing',
                     'Linear classifier arithmetic from supplied vectors', 'Classification/ranking arithmetic and bootstrap intervals'],
        'not_independently_repeated': ['MiniLM embedding generation', 'Qwen model inference'],
        'numeric_differences': differences,
    }
    summary = {'reviewed':50, 'known_labels':48, 'unknown_excluded':2, 'class_counts':{'Low':41,'Medium':6,'High':1},
        'methods': compact, 'llm_raw_label_counts': dict(raw_counts), 'llm_evidence_failures':failure_counts,
        'description_first_top10': top_rows,
        'paired_bootstrap_macro_f1_difference_vs_keywords':m['paired_bootstrap_macro_f1_difference_vs_keywords']}
    for name, data in [('verification.json', verification), ('summary.json', summary), ('llm-evidence-audit.json', evidence_failures)]:
        (out/name).write_text(json.dumps(data, indent=2, ensure_ascii=False)+'\n')
    (out/'metrics.json').write_bytes(metrics_path.read_bytes())
    (out/'predictions.json').write_bytes((score/'predictions.json').read_bytes())
    # Preserve the entire original upload as three small lossless text chunks.
    encoded = base64.b64encode(args.archive.read_bytes()).decode('ascii')
    for i in range(0, len(encoded), 150000):
        (out/f'original-results.part{i//150000+1}.b64').write_text(encoded[i:i+150000]+'\n')

    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.7), gridspec_kw={'wspace':0.55})
    chart_order = ['description_first','tfidf','minilm_classifier','keywords','qwen_labels','qwen_evidence_checked','direct_similarity']
    short = ['Description-first','TF-IDF','MiniLM classifier','Keywords','Qwen labels','Qwen + evidence','Thesis similarity']
    for ax, metric, title, maximum in [(axes[0], 'three_class_macro_f1', 'Classification: three-class macro-F1', .6), (axes[1], 'precision_at_10', 'Ranking: relevant companies in top 10', 1.0)]:
        lookup = {r['method']:r for r in compact}
        values = [lookup[k][metric] for k in chart_order]
        for i, (key, value) in enumerate(zip(chart_order, values)):
            if value is None:
                ax.text(.01, i, 'Ranking only', va='center', color='#64748b')
                continue
            ax.barh(i, value, color='#087f8c' if key=='description_first' else '#8d9fb3', height=.56)
            ax.text(value+.012, i, f'{value:.3f}' if metric=='three_class_macro_f1' else f'{value:.1%}', va='center', fontsize=10)
        ax.set_yticks(range(7), short)
        ax.set_ylim(6.65, -.65);ax.set_xlim(0, maximum);ax.set_title(title,loc='left',fontsize=11,pad=15)
        ax.spines['left'].set_visible(False);ax.tick_params(axis='y',length=0)
        ax.grid(axis='x',alpha=.15);ax.set_axisbelow(True)
    axes[0].set_xlabel('Higher is better (maximum 1.0)')
    axes[1].set_xlabel('Medium or High ratings; ties averaged')
    fig.suptitle('Fresh-company test: observed results',x=.01,ha='left',fontsize=16,fontweight='bold')
    fig.text(.01,.01,'48 known labels · 41 Low, 6 Medium, 1 High · One reviewer · Descriptive comparisons, not proof of superiority',fontsize=9,color='#475569')
    fig.subplots_adjust(left=.17,right=.97,top=.82,bottom=.19)
    svg = io.StringIO();fig.savefig(svg,format='svg',metadata={'Date':None})
    if args.preview:
        fig.savefig(args.preview,dpi=140,bbox_inches='tight')
    plt.close(fig)
    plot = svg.getvalue()[svg.getvalue().index('<svg'):]
    headers = ['Method','Relevance precision','Relevance recall','Macro-F1','Precision@10','NDCG@10','Label coverage']
    ci = m['paired_bootstrap_macro_f1_difference_vs_keywords']['description_first']
    report = f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Venture Sourcing Lab — fresh-company results</title>
<style>body{{margin:0;background:#f3f5f8;color:#172b42;font:16px/1.55 system-ui,sans-serif}}main{{max-width:1120px;margin:32px auto;background:white;padding:44px 48px}}h1{{font-size:34px;line-height:1.16;margin:8px 0 16px}}h2{{margin:34px 0 12px;font-size:23px}}h3{{font-size:18px}}.eyebrow,.muted{{color:#52657a}}.eyebrow{{font-size:13px;letter-spacing:1px;text-transform:uppercase}}.lead{{font-size:20px;max-width:950px}}.metrics{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin:24px 0}}.metric{{border-top:3px solid #087f8c;padding:14px 0}}.value{{font-size:34px;font-weight:700}}.metric small{{display:block;color:#52657a}}table{{width:100%;border-collapse:collapse;font-size:13px;line-height:1.4}}th,td{{padding:11px 9px;text-align:left;border-bottom:1px solid #dce3eb}}th{{background:#eef3f7;color:#253f58}}tbody tr:nth-child(even){{background:#f8fafc}}.note{{background:#f0f6f7;border-left:3px solid #087f8c;padding:14px 18px}}.scroll{{overflow-x:auto}}svg{{max-width:100%;height:auto}}li{{margin:8px 0}}code{{overflow-wrap:anywhere;font-size:12px}}footer{{border-top:1px solid #dce3eb;margin-top:30px;padding-top:14px;font-size:12px;color:#52657a}}@media(max-width:700px){{main{{margin:0;padding:24px 18px}}.metrics{{grid-template-columns:1fr}}h1{{font-size:28px}}}}@media print{{body{{background:white}}main{{margin:0;padding:12px}}h2{{break-after:avoid}}tr{{break-inside:avoid}}}}</style>
<main><div class="eyebrow">Venture Sourcing Lab · October 11, 2026 · Frozen-model evaluation</div>
<h1>The models find some relevant companies.<br>The shortlist still needs better filtering.</h1>
<p class="lead">The description-first classifier had the best observed macro-F1 and NDCG@10. It tied MiniLM at five relevant companies in the top ten. It also generated eleven irrelevant classification flags. The small test does not establish a reliable overall winner.</p>
<div class="metrics"><div class="metric"><div class="value">5 of 10</div><small>Top-ranked companies rated Medium or High<br>Description-first and MiniLM</small></div><div class="metric"><div class="value">6 of 7</div><small>Relevant companies flagged by description-first<br>85.7% relevance recall within this sample</small></div><div class="metric"><div class="value">11 of 17</div><small>Description-first flags rated Low by the reviewer<br>35.3% relevance precision</small></div></div>
<p class="muted">50 reviewed companies: 25 SEC-containing and 25 news-only. Classification and the main rankings use 48 known labels; two Unknown labels are excluded. Relevant means Medium or High. Financing eligibility is separate.</p>
{plot}
<h2>Model comparison</h2><div class="scroll">{table(headers,method_rows)}</div>
<p class="muted">Precision: of the companies a model flags Medium/High, how many the reviewer agrees are relevant. Recall: of the seven reviewer-relevant companies, how many it flags. Macro-F1 averages class-specific F1 across Low, Medium and High. Precision@10 measures relevance among the first ten ranked companies. NDCG rewards placing stronger matches nearer the top, using gains 0/1/3. Coverage is the fraction of the 48 known-label rows receiving an accepted class. Direct similarity has no classification threshold, so classification metrics are unavailable.</p>
<p class="note">Keyword rules classified every company as Low and tied every ranking score. Their 85.4% accuracy therefore masks 0% relevant-company recall. Their 14.6% Precision@10 is an average over tied orderings, not a successful selected shortlist. Qwen ranking figures also average ties.</p>
<h2>What the first ten recommendations actually contained</h2>{table(['Rank','Company','Your relevance','Model class','Source group'],top_rows)}
<p>The description-first model ranked Ema eighth and called it Medium, while you rated it High. It missed XBP Global at the relevance classification threshold. All classifiers failed to predict Ema's exact High class. The top-ten list still contains institutional-investment tools, energy, AI infrastructure and other companies outside your focus.</p>
<h2>Why the local LLM returned 12 invalid responses</h2>{table(['Reason','Count'],list(failure_counts.items()))}
<p>All 50 raw answers had parseable labels under the labels-only endpoint. The evidence gate rejected 12: six quotes exceeded 20 words, three changed only whitespace, and three added an unsupported insurance connection. For three sparse SEC inputs containing only “Form D” and “Commercial”, Qwen supplied “Insurance-related customer or workflow” and predicted High. That claim was absent from the evidence. These failures must remain distinct from formatting failures.</p>
<p>The full run accepted 38/50 responses after the evidence gate. Among the 48 known human labels, 37/48 were accepted (77.1% coverage). The gate's rejected classifications remain in the evaluation denominator. Exact quote matching is a useful check but does not by itself validate the business interpretation.</p>
<h2>What this supports for the capstone</h2>
<ul><li><strong>Classification and ranking are different.</strong> MiniLM tied the best Precision@10 but had much lower classification precision than TF-IDF. Improving the shortlist is not the same as accurately assigning Low/Medium/High.</li>
<li><strong>Business descriptions matter.</strong> Description-first had the best observed macro-F1 (0.426), versus 0.365 for original TF-IDF and 0.307 for keyword rules. This is suggestive, not conclusive.</li>
<li><strong>The LLM did not outperform the simpler classifiers here.</strong> Labels-only macro-F1 was 0.288, and evidence-checked macro-F1 was 0.256. More complex models are not automatically better for this task.</li>
<li><strong>The source pool is noisy.</strong> Seven of 50 sampled companies were rated relevant. This 14% broad-pool yield is not model precision and does not estimate venture-market prevalence.</li></ul>
<h2>Limits that must accompany the results</h2>
<p>There is one reviewer, six Medium cases and only one High case. The paired 95% bootstrap interval for the description-first macro-F1 difference versus keywords is {ci[0]:.3f} to {ci[1]:.3f}; it includes zero. These intervals are descriptive and unstable with so few positives. No multiple-comparison superiority claim is justified.</p>
<p>The source-balanced test represents collected candidates, not all venture companies or a production search distribution. Recall is within this sample. Ten descriptions were missing; the collector snapshot also had 80 unprocessed SEC filings and failed sources. The reviewer added external evidence in some notes and changed three source cells; models used the unchanged original text. Disclose that evidence asymmetry.</p>
<p>Your feedback includes enterprise capabilities with potential Unum uses, while the frozen rubric demands supported insurance/benefits use cases. That mismatch may explain some disagreements. A future rubric should define insurer use cases clearly; enterprise size alone should not qualify a company. Preserve this test and treat later changes as development requiring a new evaluation set.</p>
<p>The run used Ollama 0.40.2 under the recorded post-label runtime amendment. Model artifacts, prompts, text and labels were unchanged. Verification reproduced metrics to within 1.2×10<sup>−16</sup>; raw inference and embedding generation were not independently rerun.</p>
<h2>Next development cycle</h2><ol><li>Define the specific Unum workflows that qualify an enterprise tool and document the revised rubric prospectively.</li><li>Improve identity matching and company descriptions before ranking. Keep sparse SEC filings in an explicit insufficient-evidence queue.</li><li>Evaluate a thesis-focused candidate selection stage. Retain difficult negatives and report how many candidates it removes or misses.</li><li>Separate quote-length/whitespace failures from unsupported claims in LLM handling. Any revised policy belongs in a new development version; do not recalculate this frozen result as if it were unchanged.</li><li>Use a new test to measure shortlist quality, with enough relevant companies to assess recall and full disclosure of its sampling design.</li></ol>
<footer>Source: submitted fresh-review-results-2026-10-11.zip; frozen packet, human labels and saved raw model outputs. No paid inference, retraining, new company labels or website deployment was performed during verification.<br>Protocol: {html.escape(m['protocol_version'])}<br>Archive SHA-256: <code>{sha(args.archive)}</code><br>Full denominators, confusion matrices, source subgroups, Unknown bounds and bootstrap intervals remain in metrics.json. All-50 Precision@10 bounds remain 50–50% for description-first and MiniLM because neither Unknown enters their top ten.</footer></main></html>'''
    (out/'report.html').write_text(report)
    md = '# Fresh-company model evaluation — October 11, 2026\n\n'
    md += 'Verified 50 companies, 48 known labels (41 Low, 6 Medium, 1 High), two Unknown excluded. Relevant means Medium or High. Financing eligibility is separate.\n\n'
    md += '| '+' | '.join(headers)+' |\n| '+' | '.join(['---']*len(headers))+' |\n'
    md += '\n'.join('| '+' | '.join(row)+' |' for row in method_rows)+'\n\n'
    md += 'Description-first has the best observed macro-F1 and NDCG@10, tied with MiniLM at 5/10 relevant top-ranked companies. It flags 17 companies: six relevant and eleven irrelevant. It misses XBP Global; Ema is ranked eighth but classified Medium instead of the reviewer’s High. No classifier predicts the sole High case correctly.\n\n'
    md += f'Its paired bootstrap macro-F1 difference versus keywords has a descriptive 95% interval [{ci[0]:.3f}, {ci[1]:.3f}], including zero. Do not claim a reliable overall winner. Keyword accuracy is 85.4% because every prediction is Low; relevance recall is zero. Tied keyword/Qwen rankings are averaged. Direct similarity has no classification threshold.\n\n'
    md += 'Qwen: 50 parseable raw labels. Twelve evidence failures: six over-length quotes, three whitespace-only mismatches, three unsupported insurance claims. 38/50 pass the full evidence check; among known labels 37/48 pass. Full denominators are retained.\n\n'
    md += 'Limits: one reviewer; only one High; equal-source broad-pool sampling; sparse descriptions; missing collector coverage; reviewer/model evidence asymmetry; a frozen insurance-specific rubric that may be narrower than the reviewer’s enterprise-use interests. The documented Ollama 0.40.2 amendment occurred after human review. These labels cannot be used for tuning while this is described as untouched test performance.\n\n'
    md += 'Verification recomputed saved classifier arithmetic, raw-answer parsing, metrics and bootstrap intervals without new inference. The only numerical differences are NDCG rounding at at most 1.2e-16. Original packet, labels and runtime bundle match the committed versions. Raw embedding generation and Qwen inference were not independently repeated.\n\n'
    md += 'See report.html for the figure, top ten and development priorities; metrics.json for complete numeric results; verification.json for provenance; llm-evidence-audit.json for rejection details.\n\n'
    md += 'The original uploaded ZIP is preserved losslessly in original-results.part1.b64 through part3.b64. Concatenate them, base64-decode and verify SHA-256 '+sha(args.archive)+' before using. The original upload also remains Library file libfile_e8f981b9e64081918aa7e2e2bbbfebd5.\n'
    (out/'README.md').write_text(md)
    print(json.dumps({'output':str(out),'metrics_verified':True,'max_numeric_difference':max(d['absolute_difference'] for d in differences),'llm_evidence_failure_categories':failure_counts}))


if __name__ == '__main__':
    main()
