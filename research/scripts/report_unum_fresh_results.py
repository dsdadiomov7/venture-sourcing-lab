"""Present the preserved first U5 test; no new predictions or parameter changes."""
import base64
from collections import Counter
import hashlib
import html
import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs/unum_fresh_results_2026-10-14'
NAMES={'unum_v041':'New Unum rules + ML tie-break','legacy_description_first':'Earlier trained TF-IDF model','keywords_common_input':'Keyword baseline'}
ORDER=list(NAMES)
COLORS=['#C16C36','#247D83','#7F8C9D']
def pct(x):return '—' if x is None else f'{100*x:.1f}%'
def esc(x):return html.escape(str(x))
def table(headers,rows):return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+esc(x)+'</th>' for x in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(x)+'</td>' for x in r)+'</tr>' for r in rows)+'</tbody></table></div>'


def main():
    m=json.loads((OUT/'metrics.json').read_text());pred=json.loads((OUT/'predictions.json').read_text())
    v=json.loads((OUT/'verification.json').read_text())
    labels=json.loads((ROOT/'outputs/unum_fresh_labels_2026-10-14/labels.json').read_text())
    lm={r['review_id']:r for r in labels['records']}
    packet=json.loads((ROOT/'outputs/unum_fresh_review_2026-10-13/review-packet.json').read_text())
    pm={r['review_id']:r for r in packet['records']}
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False})
    fig,axes=plt.subplots(1,2,figsize=(11,3.7),gridspec_kw={'wspace':.2})
    short=['New rules','Earlier ML','Keywords']
    for ax,values,title,lim in [
        (axes[0],[m['models'][k]['ranking_known_labels'][0]['precision']*100 for k in ORDER],'Relevant among top 10 (Precision@10)',100),
        (axes[1],[m['models'][k]['classification']['broad']['recall']*100 for k in ORDER],'Relevant identified by classifier (recall)',100)]:
        ax.barh(short,values,color=COLORS,height=.55);ax.invert_yaxis();ax.set_xlim(0,lim);ax.set_xticks([0,25,50,75,100],['0%','25%','50%','75%','100%']);ax.set_title(title,loc='left',fontsize=11,pad=16)
        ax.grid(axis='x',color='#E5EAF0',linewidth=.7);ax.set_axisbelow(True);ax.tick_params(axis='y',length=0)
        for i,val in enumerate(values):ax.text(val+2,i,f'{val:.1f}%',va='center',fontweight='bold',color='#203345')
    fig.subplots_adjust(left=.11,right=.97,top=.82,bottom=.24)
    fig.text(.03,.065,'49 known labels; 10 relevant (all Medium). Keyword ranks average ties; the 33.2% is an expectation.\nClassification thresholds and ranking scores are different outputs. No method was tuned on this test.',fontsize=9,color='#566778')
    fig.savefig(OUT/'comparison.png',dpi=180,facecolor='white');fig.savefig(OUT/'comparison.svg',facecolor='white');plt.close(fig)
    metrics_rows=[];rank_rows=[]
    for key in ORDER:
        c=m['models'][key]['classification'];b=c['broad'];r10,r20=m['models'][key]['ranking_known_labels']
        metrics_rows.append([NAMES[key],f"{b['tp']} / 10",str(b['fp']),pct(b['precision']),pct(b['recall']),f"{b['f1']:.3f}",f"{c['macro_f1']:.3f}",pct(c['accuracy'])])
        rank_rows.append([NAMES[key],pct(r10['precision']),pct(r10['recall']),f"{r10['ndcg_exponential_gain']:.3f}",pct(r20['precision']),pct(r20['recall']),f"{r20['ndcg_exponential_gain']:.3f}"])
    confusion=[]
    for key in ORDER:
        matrix=m['models'][key]['classification']['confusion_rows_low_medium_high_columns_low_medium_high_abstain']
        confusion.append('<h3>'+NAMES[key]+'</h3>'+table(['Human label / predicted','Low','Medium','High','Abstain'],[[name]+list(map(str,row)) for name,row in zip(['Low (39)','Medium (10)','High (0)'],matrix)]))
    cases=[]
    for r in pred:
        if lm[r['review_id']]['public_fit']!='Medium':continue
        desc=pm[r['review_id']]['description_sourced']
        grade=lambda key: {-1:'Abstain',0:'Low',1:'Medium',2:'High'}[r['methods'][key]['grade']]
        cases.append([esc(r['company']),'Yes' if desc else 'No',esc(r['capability']['status']),grade('legacy_description_first'),grade('keywords_common_input')])
    ranked=sorted(pred,key=lambda r:(-r['methods']['unum_v041']['score'],r['review_id']))
    allrows=[]
    for i,r in enumerate(ranked,1):
        p=pm[r['review_id']];u=p['description_url'];company=esc(r['company'])
        if u:company=f'<a href="{esc(u)}">{company}</a>'
        allrows.append([str(i),r['review_id'],company,esc(lm[r['review_id']]['public_fit']),esc(r['capability']['status']),esc(r['source_group']),esc(p['features']['product_description'] or p['description_gap'])])
    chart='data:image/png;base64,'+base64.b64encode((OUT/'comparison.png').read_bytes()).decode()
    content=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Unum ranking evaluation — October 14, 2026</title>
<style>*{{box-sizing:border-box}}body{{margin:0;background:#F4F6F8;color:#203345;font:16px/1.6 system-ui,-apple-system,sans-serif}}main{{max-width:1180px;margin:42px auto;padding:0 26px 56px}}header{{border-bottom:2px solid #203345;padding-bottom:28px;margin-bottom:26px}}.eyebrow{{font-size:13px;letter-spacing:.12em;text-transform:uppercase;color:#657789}}h1{{font-size:38px;line-height:1.15;max-width:930px;margin:12px 0 18px;letter-spacing:-.035em}}h2{{font-size:24px;line-height:1.3;margin:4px 0 16px}}h3{{font-size:18px}}p{{max-width:1000px}}.lede{{font-size:19px;color:#425B70}}.cards{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:26px 0}}.card,section{{background:white;border:1px solid #DEE5EB;border-radius:12px;padding:22px}}.card strong{{display:block;font-size:30px;line-height:1.2}}.card span,.small{{font-size:13px;color:#596D7F}}section{{margin:20px 0;padding:28px}}.callout{{border-left:4px solid #C16C36;background:#FFF8F1;padding:16px 22px}}img{{display:block;width:100%;height:auto}}.scroll{{overflow:auto}}table{{border-collapse:collapse;width:100%;font-size:14px}}td,th{{padding:12px 11px;border-bottom:1px solid #E2E8ED;text-align:left;vertical-align:top}}th{{background:#ECF1F5;color:#203345;font-size:13px}}td:first-child{{font-weight:600}}a{{color:#176D78}}li{{margin:8px 0}}details{{margin-top:16px}}summary{{cursor:pointer;font-weight:650;padding:12px;background:#EDF3F5;border-radius:6px}}.wide td:last-child{{min-width:300px}}code{{word-break:break-all;font-size:12px}}footer{{font-size:13px;color:#657789;margin-top:30px}}@media(max-width:700px){{main{{padding:0 14px}}h1{{font-size:29px}}.cards{{grid-template-columns:repeat(2,1fr)}}section{{padding:18px}}}}@media print{{body{{background:white;font-size:11px}}main{{margin:0;max-width:none;padding:0}}header{{padding-bottom:12px}}h1{{font-size:26px}}section{{border:0;border-radius:0;padding:8px 0;break-inside:avoid}}.cards{{margin:12px 0}}.card{{padding:10px}}.card strong{{font-size:22px}}details{{display:none}}a{{color:inherit}}table{{font-size:10px}}td,th{{padding:6px}}}}</style></head><body><main>
<header><div class="eyebrow">Venture Sourcing Lab · Frozen company test · October 14, 2026</div><h1>The new rules missed most of the opportunities the reviewer considered worth exploring.</h1><p class="lede">The earlier trained model found 6 of 10 relevant companies. The new rules found 1. This test does not support replacing the earlier model with the rule-led ranking.</p><p class="small">Public capability fit for insurance automation, related InsurTech and employee-benefits AI. One reviewer. No training or tuning on this test.</p></header>
<div class="cards"><div class="card"><strong>50</strong><span>companies reviewed · 25 SEC / 25 news</span></div><div class="card"><strong>10</strong><span>Medium · 39 Low · 1 Unknown · 0 High</span></div><div class="card"><strong>32 / 50</strong><span>sourced descriptions available to models</span></div><div class="card"><strong>−10 pp</strong><span>new minus earlier ML Precision@10</span></div></div>
<section><h2>What the comparison shows</h2><img src="{chart}" alt="New rules Precision at 10 is 20 percent versus earlier ML 30 percent and keywords 33.2 percent; recall is 10, 60 and 10 percent respectively."><div class="callout"><strong>Primary result:</strong> Precision@10 was 20% for the new ranking and 30% for the earlier model. The paired, source-stratified bootstrap interval for the difference is <strong>−30 to +20 percentage points</strong> (95%, 2,000 resamples). This small sample does not establish a reliable advantage for either method on that metric.</div><p>Keyword Precision@10 is 33.2% after averaging across ties. Only one company has a positive keyword score; the other 31 scored companies tie at zero. This is an expected result over tied orders, not a dependable three-company shortlist. Its 100% classification precision comes from a single positive prediction.</p></section>
<section><h2>Classification results</h2><p class="small">Relevant means Medium or High. The Unknown row is excluded. Missing-description abstentions remain in the 49 known-label rows and count as classification errors or missed positives.</p>{table(['Method','Relevant found','False positives','Precision','Recall','Binary F1','Macro-F1¹','Accuracy'],metrics_rows)}<p class="small">¹ The frozen macro-F1 averages Low, Medium and High, assigning zero to undefined F1. There are no High examples, so this is not evidence about performance on highly relevant companies. A trivial all-Low prediction would score 79.6% accuracy while finding none of the relevant companies; accuracy alone is misleading here.</p></section>
<section><h2>Ranking results</h2>{table(['Method','P@10','Recall@10','NDCG@10','P@20','Recall@20','NDCG@20'],rank_rows)}<p class="small">Ranks use 49 known labels; ties are averaged. NDCG rewards relevant companies appearing earlier, with fixed Low / Medium / High gains of 0 / 1 / 3. The new method's NDCG@10 is slightly higher despite lower P@10 because the position of hits matters. Full-pool precision bounds with the Unknown assigned Low or High are identical at K=10 and K=20 because it is outside those cutoffs. Recall is relative to this reviewed sample, not all relevant companies in the market.</p></section>
<section><h2>Two separate problems</h2><h3>1. Collection and description coverage</h3><p>Only 9 of 25 SEC companies and 23 of 25 news companies have usable sourced descriptions. All three methods abstain on the other 18. Seventeen abstentions have known human labels, including one Medium company, Arceus. Your newly supplied description of Arceus remains a reviewer note and was not inserted into the frozen model input.</p><p>The 24 known SEC labels are all Low; the remaining SEC row is Unknown. All 10 Medium labels come from the news stratum. That describes this sample, and does not establish that SEC data lacks useful companies. Real-estate entities, holding vehicles, unrelated industries, contracts and purchase orders entered the broad collector sample. The pipeline needs better entity and event screening.</p><h3>2. Capability matching</h3><p>The new rules missed eight Medium companies even though they had sourced descriptions. They placed broad AI, legal, marketing and care-related capabilities below several adjacent-sector companies. This pattern suggests that rigid terminology and tier ordering do not capture the reviewer's judgment about possible enterprise applications.</p>{table(['Reviewer Medium company','Description supplied','New-rule result','Earlier ML label','Keyword label'],cases)}<p class="small">These are post-test observations, not independent proof of specific Unum applications. Soteris illustrates a rubric boundary: the rules map adjacent P&amp;C activity to Low; the reviewer considered potential transfer sufficient for Medium. No label or rule was changed after observing this discrepancy.</p></section>
<section><h2>What to present to the professor</h2><p><strong>Research finding:</strong> In a blinded, 50-company evaluation, a transparent rule layer did not improve the prespecified top-10 ranking metric over an existing text classifier. The earlier model recovered more of the reviewer-labeled relevant companies, but had more false positives. Missing company descriptions and broad-source collection noise constrained all methods.</p><p><strong>Contribution:</strong> The study distinguishes collection quality, evidence coverage, classification, ranking and internal strategic preference. It preserves SEC provenance and evaluates predictions against labels collected before scoring, rather than demonstrating the system on selected successes.</p><p><strong>Limitations:</strong> One reviewer, 10 positive examples, no High examples, an intentionally balanced source sample from the October 9 archive, and uncertain identities. Optional priority equals public fit on all 50 rows; this is not independent validation. Some notes blend evidence uncertainty or differentiation with capability fit. Labels remain as submitted, including a Low rating accompanied by “no idea.” The new public-fit target and refreshed evidence prevent interpreting absolute scores against older tests as a controlled improvement.</p><p><strong>Next development work:</strong> Improve issuer-to-website matching and classify event/entity types before presenting a shortlist. Build a new development set around concrete business tasks and negative examples. Train or calibrate on development data, then evaluate on another untouched set. Keep this result as the preserved first test; do not tune on these labels and reuse them as a holdout. No website deployment or model change was made.</p></section>
<section><h2>Definitions</h2><ul><li><strong>Precision:</strong> relevant companies among those predicted relevant.</li><li><strong>Recall:</strong> relevant companies found out of the 10 reviewer-labeled relevant companies.</li><li><strong>F1:</strong> harmonic mean of precision and recall.</li><li><strong>Precision@10:</strong> fraction relevant among the first ten ranked companies.</li><li><strong>Coverage:</strong> the model has usable evidence for 32/50 companies (64%). Within known labels, that is 32/49 (65.3%).</li></ul><p class="small">New rules are a lexical capability tier with the existing ML score used within tiers; they are not a newly trained classifier. Earlier ML is the frozen description-first TF-IDF classifier. Keywords use the frozen baseline on the same available description and collected-industry input. Optional priority and notes are excluded from all model inputs and metrics.</p></section>
<section><h2>Audit and detailed results</h2><p>Labels were saved and verified in GitHub before scoring. Original company descriptions and identities were unchanged. Excel rewrote 16 long hyperlink formulas; their URL strings were verified as equivalent. The original model, protocol and input hashes still match. Metric counts, F1, tie handling, NDCG and the bootstrap interval were independently checked from the saved predictions.</p><p class="small">Preparation deviation retained: Arceus received one additional identity-search query beyond the two-query limit, yielding no usable description. No replacement or pre-label scoring occurred.</p><p class="small">Label-freeze commit: <code>a5c93447b7b73a22fbe06942e063b98642ebb0c0</code><br>Packet SHA-256: <code>{labels['packet_sha256']}</code><br>Results are preserved alongside metrics.json, predictions.json, manifest.json and verification.json in the private research branch.</p><details><summary>Confusion matrices</summary>{''.join(confusion)}</details><details><summary>All 50 rows in the new ranking order</summary><p class="small">Rows tied on score are displayed by ID; metrics average ties. Human Unknown remains visible here. Expand company links to inspect the frozen description sources.</p><div class="wide">{table(['Display order','ID','Company','Human fit','New-rule tier','Source','Frozen description / gap'],allrows)}</div></details></section>
<footer>Single-reviewer capstone research. This report evaluates capability relevance, not confirmed funding stage, investment suitability, current fundraising or financial returns.</footer></main></body></html>'''
    (OUT/'report.html').write_text(content)
    summary='''# Unum frozen evaluation, October 14, 2026

The returned workbook contains 50 complete labels: 10 Medium, 39 Low, 1 Unknown, no High. All labels and notes were preserved. No evidence text or identity changed; 16 Excel LONGTEXT formula rewrites preserved the same URL strings. Labels were frozen and fetched back from GitHub before model scoring at commit a5c93447b7b73a22fbe06942e063b98642ebb0c0.

| Method | Relevant found / 10 | False positives | Precision | Recall | Binary F1 | P@10 |
|---|---:|---:|---:|---:|---:|---:|
| New Unum rules + ML tie-break | 1 | 1 | 50.0% | 10.0% | 0.167 | 20.0% |
| Earlier trained TF-IDF | 6 | 7 | 46.2% | 60.0% | 0.522 | 30.0% |
| Keywords | 1 | 0 | 100.0% | 10.0% | 0.182 | 33.2% |

Primary P@10 difference (new minus earlier ML) = -10 percentage points; paired stratified 95% bootstrap percentile interval = [-30, +20] percentage points, 2,000 resamples. No reliable improvement established. Keyword P@10 averages a large score tie and its classification precision is based on one positive prediction. NDCG@10 is 0.315, 0.288 and 0.421 respectively; not every metric moves in the same direction.

32/50 descriptions are available (9 SEC, 23 news). All methods abstain on the 18 missing descriptions, including 17 known-label rows. Unknown human labels are excluded, abstentions on known labels are not discarded. Eight of the new rules' nine false negatives have descriptions; the remaining miss is Arceus. Missing evidence alone therefore does not explain the recall problem.

All 10 positive labels are news-only. SEC has 24 Low and 1 Unknown. This is a sample finding, not proof SEC cannot yield relevant companies. No High labels means no test of High-class recall. One reviewer, potential mixing of strategic preference/evidence uncertainty with public fit, and incomplete identities limit conclusions. Labels are not silently adjudicated. Previous tests used a different target/evidence; absolute before/after scores are not a controlled comparison.

The new rule layer is lexical, with the earlier classifier as a within-tier tie-break. It is not a newly trained model. No models were retrained, no rules changed, no website deployed. Preserve this first result. Future changes need development data and another untouched test.

Files: report.html (standalone report with embedded figure), comparison.svg (exportable scientific figure), metrics.json (full frozen metrics), predictions.json (first predictions), manifest.json (input hashes), verification.json (independent calculation checks).

Verification reruns metrics from saved predictions only. It does not rerun model scoring. Reproduction code: research/scripts/import_unum_fresh_labels.py, evaluate_unum_fresh.py (previously frozen), verify_unum_fresh_results.py, report_unum_fresh_results.py. The uploaded workbook remains in its original private file record; its SHA-256 is saved with labels. No reviewer note is inserted into model inputs.
'''
    (OUT/'README.md').write_text(summary)
    (OUT/'comparison.png').unlink()  # Render intermediate is embedded in report.html.
    print('Created report.html, README.md and comparison.svg from preserved first results.')


if __name__=='__main__':main()
