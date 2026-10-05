"""Build a presentation handout from frozen comparison results and source records."""
import argparse
import json
from pathlib import Path
from urllib.parse import urlparse
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image, KeepTogether

ROOT=Path(__file__).resolve().parents[1]
BLUE='#153B50'; TEAL='#187C81'; GRAY='#536775'


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    font_dir=Path('/usr/share/fonts/truetype/dejavu')
    for name,file in [('ReportSans','DejaVuSans.ttf'),('ReportSans-Bold','DejaVuSans-Bold.ttf')]:
        pdfmetrics.registerFont(TTFont(name,str(font_dir/file)))
    pdfmetrics.registerFontFamily('ReportSans',normal='ReportSans',bold='ReportSans-Bold',italic='ReportSans',boldItalic='ReportSans-Bold')
    r=json.loads((ROOT/'outputs/r1_descriptions_2026-10-05/comparison.json').read_text())
    desc=json.loads((ROOT/'data/enrichment/r1_company_descriptions_2026-10-05.json').read_text())
    m=r['all_scorable']['after']; before=r['all_scorable']['before']; paired=r['covered_only_paired']['after']
    rk=next(x for x in m['ranking'] if x['k']==10)
    styles=getSampleStyleSheet()
    styles.add(ParagraphStyle(name='TitleX',fontName='ReportSans-Bold',fontSize=23,leading=28,textColor=colors.HexColor(BLUE),spaceAfter=17))
    styles.add(ParagraphStyle(name='HeadX',fontName='ReportSans-Bold',fontSize=14,leading=18,textColor=colors.HexColor(BLUE),spaceBefore=12,spaceAfter=8))
    styles.add(ParagraphStyle(name='BodyX',fontName='ReportSans',fontSize=9.5,leading=13.5,textColor=colors.HexColor(BLUE),spaceAfter=8))
    styles.add(ParagraphStyle(name='SmallX',fontName='ReportSans',fontSize=8,leading=10.5,textColor=colors.HexColor(GRAY),spaceAfter=5))
    def clean(s):return str(s).replace('–','-').replace('—','-').replace('‑','-').replace('™','(TM)').replace('’',"'").replace('“','"').replace('”','"').replace('…','...')
    def p(s,style='BodyX'):return Paragraph(clean(s),styles[style])
    def table(data,widths):
        t=Table([[p(escape(str(v)),'SmallX') for v in row] for row in data],colWidths=widths,repeatRows=1)
        t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#E5F0F2')),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,0),.7,colors.HexColor(TEAL)),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F6F8FA')]),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),5)]))
        return t
    pct=lambda v:f'{100*v:.1f}%'
    blocks=[]
    blocks += [p('VENTURE SOURCING LAB / RESEARCH NOTE','SmallX'),p('Can company descriptions<br/>improve the first baseline?','TitleX'),p('Single-reviewer calibration | 50 companies | Source snapshot: October 5, 2026','SmallX'),p('<b>Result:</b> 42 company descriptions were sourced, but the frozen keyword model produced the same scores. It retrieved 2 of 26 reviewer-relevant companies. This is a baseline diagnostic, not evidence of a successful trained ML model.')]
    data=[['Metric / all 47 scorable companies','Before','With descriptions'],['Broad precision (relevant = some or high)',pct(before['broad_relevance']['precision']),pct(m['broad_relevance']['precision'])],['Broad recall',pct(before['broad_relevance']['recall']),pct(m['broad_relevance']['recall'])],['Broad F1',pct(before['broad_relevance']['f1']),pct(m['broad_relevance']['f1'])],['Three-class accuracy',pct(before['accuracy']),pct(m['accuracy'])],['Three-class macro F1',pct(before['macro_f1']),pct(m['macro_f1'])],['High-relevance recall','0.0%','0.0%'],['Broad Precision@10, tie-averaged',pct(rk['tie_averaged_broad_precision']),pct(rk['tie_averaged_broad_precision'])],['Broad Recall@10, tie-averaged',pct(rk['tie_averaged_broad_recall']),pct(rk['tie_averaged_broad_recall'])],['Graded NDCG@10, tie-averaged',f"{rk['tie_averaged_ndcg_exponential_gain']:.3f}",f"{rk['tie_averaged_ndcg_exponential_gain']:.3f}"],['Broad ROC-AUC',f"{m['broad_score_metrics']['roc_auc']:.3f}",f"{m['broad_score_metrics']['roc_auc']:.3f}"],['Broad average precision (AP)',f"{m['broad_score_metrics']['average_precision']:.3f}",f"{m['broad_score_metrics']['average_precision']:.3f}"]]
    blocks += [table(data,[320,90,90]),Spacer(1,12),p('What was held constant','HeadX'),p('The same 47 known relevance labels, keywords, weights and score thresholds: medium at 3; high at 7. The three insufficient-information labels stay unknown and are excluded. No model was fitted and no parameter was tuned.'),p('Baseline inputs were supplied headlines and SEC industries. The comparison adds only the sourced excerpt as product_description. Eight unsourced rows retain their original inputs. Stage and funding recency are separate, unverified eligibility dimensions.'),p('An always-low three-class baseline also scores 44.7% accuracy. The relevant share is 26/47 (55.3%); average precision of 0.563 is only slightly above that prevalence reference.','SmallX')]
    blocks += [PageBreak(),p('What the metrics mean','TitleX'),p('Use the confusion matrix to explain the result before discussing the ranking scores.')]
    blocks += [table([['Human label / model decision','Not retrieved','Retrieved'],['Not relevant','20 true negatives','1 false positive'],['Somewhat or highly relevant','24 false negatives','2 true positives']],[230,135,135]),Spacer(1,8)]
    blocks += [p('<b>Precision = TP / (TP + FP) = 2 / 3 = 66.7%.</b> Of the three companies the model retrieved, two were relevant according to R1.'),p('<b>Recall = TP / (TP + FN) = 2 / 26 = 7.7%.</b> Of all 26 relevant companies, the model found only two.'),p('<b>F1 = 2PR / (P + R) = 13.8%.</b> This combines precision and recall; the low recall drives the low F1.'),p('<b>Macro F1</b> averages the F1 scores for low, medium and high relevance equally. No company was predicted high. Undefined precision is reported as zero with that support disclosed.')]
    blocks += [table([['Human class','Precision','Recall','F1','Support']]+[[name,pct(m['per_class'][name]['precision']),pct(m['per_class'][name]['recall']),pct(m['per_class'][name]['f1']),m['per_class'][name]['support']] for name in ['low','medium','high']],[160,85,85,85,85])]
    blocks += [p('Ranking and threshold trade-offs','HeadX'),p('<b>Precision@10</b> is the relevant share of the first 10 companies; <b>Recall@10</b> is the share of all relevant companies found there. <b>NDCG@10</b> rewards placing highly relevant companies nearer the top (gains: 0, 1, 3; logarithmic rank discount).'),p('43 of 47 companies tie at score zero. Headline ranking metrics average over random order within each tie, so an arbitrary company ID cannot inflate the result. High-only Precision@10 is 35.3%; high-only Recall@10 is 27.2%.'),p('<b>ROC-AUC</b> measures positive-versus-negative score ordering; 0.5 is the chance reference. <b>AP</b> summarizes precision across recall changes using raw scores. Neither is a probability-calibration measure. AP here is not trapezoidal PR-AUC.','SmallX')]
    blocks += [PageBreak(),p('Coverage, limitations and next experiment','TitleX')]
    blocks += [table([['Description coverage','Sourced','Total'],['All reviewed companies','42 (84%)','50'],['SEC-origin companies','12 (60%)','20'],['News-origin companies','30 (100%)','30'],['Known relevance labels with descriptions','40','47']],[300,100,100]),Spacer(1,9),p('Coverage is uneven: low relevance 16/21, medium 12/13, high 12/13, unknown 2/3. All eight missing descriptions are SEC-origin. A covered-only paired comparison uses the same 40 companies on both sides: precision 66.7%, recall 8.3%, F1 14.8%; again unchanged.'),p('Study limits','HeadX'),p('One human reviewer, as requested. There is no independent agreement score. All rationale and reviewer-selected evidence URL cells were blank. Company matches are analyst assessments, not independent adjudications.'),p('This quota sample (20 SEC, 20 insurance-query news, 10 broader news controls) is not representative of the whole funding market. The 50 companies are calibration material and must stay out of a future held-out test.'),p('Descriptions are manually selected verbatim excerpts of up to 25 words, from available company overviews or product text. They can omit relevant capabilities. Collection happened after labels were available and is not blinded. Current pages are not archived snapshots for the June 30-September 27 funding window.'),p('What to say to the professor','HeadX'),p('“We built a traceable dataset and measured a transparent baseline against one reviewer. The first model misses most relevant companies. Adding this set of short company excerpts did not help, so our next experiment tests richer, consistently collected business descriptions and semantic retrieval.”'),p('Next experiment','HeadX'),p('Freeze a richer description protocol, resolve the eight missing entities where possible, and audit label disagreements separately. Compare semantic ranking with this baseline. Choose thresholds only on calibration data, then evaluate once on a fresh company-level holdout using the same metrics. Do not use this small calibration result as a generalization claim.'),p('SEC interpretation','HeadX'),p('SEC amounts sold are securities-offering disclosures. They are not automatically confirmed round sizes, venture stages or proof that a company is currently raising. This report evaluates strategic relevance only.','SmallX')]
    for start in range(0,50,10):
        blocks += [PageBreak(),p(f'Company descriptions / {start+1}-{min(start+10,50)}','TitleX'),p('Company-authored excerpts, retrieved October 5, 2026 UTC. Ellipses mark truncation. Links open the exact source page. Missing entries are not invented.','SmallX')]
        for i,row in enumerate(desc['records'][start:start+10],start+1):
            parts=[p(f"<b>{i:02d}. {escape(row['company_as_supplied'])}</b>",'SmallX')]
            if row['status']=='sourced':
                parts += [p(escape(row['description']),'SmallX'),p(f'<link href="{escape(row["source_url"])}" color="{TEAL}">{escape(urlparse(row["source_url"]).netloc)} / {row["source_type"].replace("_"," ")}</link>','SmallX')]
            else:parts += [p('<b>Missing:</b> '+escape(row['missing_reason']),'SmallX')]
            parts += [Spacer(1,2)]
            blocks.append(KeepTogether(parts))
    blocks += [PageBreak(),p('Reproduce and audit','TitleX'),p('Research is saved in the existing draft GitHub change. This handout does not deploy or change the live website.'),p('<link href="https://github.com/dsdadiomov7/venture-sourcing-lab/pull/1" color="#187C81">Open the research draft on GitHub</link>'),p('Inputs and outputs','HeadX')]
    for s in ['research/data/labels/r1_2026-10-04.json - original submitted judgments and evidence links', 'research/data/enrichment/r1_company_descriptions_2026-10-05.json - excerpts, URLs, missing reasons and identity notes', 'research/outputs/r1_descriptions_2026-10-05/comparison.json - complete predictions, features and paired metrics']:
        blocks.append(p(escape(s),'SmallX'))
    blocks += [p('Commands from repository root','HeadX')]
    for s in ['python research/scripts/build_description_snapshot.py','python research/scripts/evaluate_description_comparison.py','python -m unittest discover -s research/tests -v']:
        blocks.append(p(escape(s),'SmallX'))
    blocks += [p('Validation','HeadX'),p('Eight checks pass, including unknown-label exclusion, correct paired denominators, source-ID validation, description feature usage, prevention of notes/missing-text leakage, and tie-averaged NDCG agreement with scikit-learn. Original baseline results are preserved.'),p('Metric references','HeadX')]
    for name in ['precision_recall_fscore_support','average_precision_score','ndcg_score']:
        url=f'https://scikit-learn.org/stable/modules/generated/sklearn.metrics.{name}.html'
        blocks.append(p(f'<link href="{url}" color="{TEAL}">scikit-learn: {name}</link>','SmallX'))
    blocks += [p('Computed using scikit-learn 1.8.0. Current documentation was checked October 5, 2026. Input SHA-256 fingerprints are stored in comparison.json. Exact source links and identity notes remain in the enrichment snapshot.','SmallX')]
    def footer(canvas,doc):
        canvas.setStrokeColor(colors.HexColor('#C7D7DD'));canvas.line(48,40,564,40)
        canvas.setFillColor(colors.HexColor(GRAY));canvas.setFont('ReportSans',8)
        canvas.drawString(48,27,'Venture Sourcing Lab | Exploratory calibration | One reviewer')
        canvas.drawRightString(564,27,str(doc.page))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    SimpleDocTemplate(str(args.output),pagesize=(612,792),rightMargin=56,leftMargin=56,topMargin=42,bottomMargin=56,title='Venture Sourcing Lab - Description Enrichment and Baseline Evaluation',author='Venture Sourcing Lab').build(blocks,onFirstPage=footer,onLaterPages=footer)
    print(args.output)


if __name__=='__main__':main()
