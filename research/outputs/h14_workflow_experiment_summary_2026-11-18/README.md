# H14 error diagnosis and buyer-aware workflow experiment

Saved November 18, 2026. Decision: retain the existing model; the candidate did not pass the development gate.

## Provenance and recovery status

This report preserves results recorded in the preceding project session. The original local audit scripts, 800 out-of-fold prediction records, per-fold metrics and validation files are currently inaccessible because the execution workspace is unavailable. They are not included in this commit, and this report is not a substitute for a reproducible experiment bundle. No experiment was rerun during this save.

The preserved H14 labels and first evaluation are at commit `113845a13434c37addf5fbb722b06f52f4f58505`, under `research/outputs/h14_labels_2026-11-16/` and `research/outputs/h14_evaluation_2026-11-16/`.

## Diagnosis

The original corporate-workflow indicator matched recruiting but missed enterprise security, ERP/application support and marketing workflows. The stored-model attribution audit found:

| Company website | Reviewer rating | Model prediction | Rank | Finding |
|---|---|---|---:|---|
| [Island](https://www.island.io/) | High | Low | 12 | All six indicators were zero; enterprise language helped, while learned security/access/controls weights worked against relevance. |
| [enso](https://www.enso.bot/autonomous-marketing) | Medium | Low | 10 | All six indicators were zero; sales/agents language helped, while business/operations/team weights worked against relevance. |
| [Dodge AI](https://www.getdodge.ai/) | Medium | Low | 5 | Software indicator fired, but corporate workflow did not despite ERP/application-support evidence. |
| [HiringCafe](https://hiringcafe.com/) | Low | Low | 1 | Recruiting fired the corporate-workflow indicator, which supplied the largest positive contribution toward Medium/High versus Low. |

HiringCafe's Low/Medium/High probabilities were 0.3349869 / 0.3313803 / 0.3336328. Its first-place rank therefore did not represent a confident High classification. The corporate indicator contributed approximately +0.3025 to the Medium-versus-Low logit margin and +0.1868 to High-versus-Low.

Core workflow descriptions were already present in the missed cases. Weak lexical neighbors in development data (nearest cosine similarity approximately 0.12–0.20 across these four cases) suggest limited transferable representation, but do not prove that additional data or a semantic model will fix it. Attributions describe fitted associations, not causal business relevance.

H14 Inputs/Outputs fields were all marked “Not separately verified,” unlike some development descriptions. Those placeholder tokens also acquired learned weights. The frozen evidence was preserved.

## One development-only experiment

Hypothesis: require a business customer, exclude customer descriptions led by consumers/job seekers, and broaden corporate-workflow vocabulary. Only the corporate_workflow indicator changed; the other five indicators, weight 0.25, input descriptions, labels, classifier and folds stayed fixed. Twenty of 80 company flags changed.

The replacement flag required:
1. A business-customer term in the customer field: enterprise, business, corporate, employer, human resources/HR, recruiter, or legal/finance/IT/security/procurement/data teams.
2. No customer-field prefix identifying job seekers, individuals, consumers, patients or students.
3. A workflow term in the full description: the previous recruiting/procurement/legal/data migration/workplace collaboration/business verification/identity/document terms, plus cybersecurity/security/secure, ERP, application maintenance/support, marketing, sales, prospect outreach or campaigns.

This hypothesis was informed by H14 errors and is development analysis. H14 was not rescored, used for fitting, or relabeled.

Development inputs:
- `research/outputs/evidence80_v4_2026-11-16/model-inputs.json`
- `research/outputs/evidence80_v3_2026-11-16/targets-revised.json`
- `research/outputs/d13_setup_2026-11-11/folds.json`

Evaluation used the existing 80 development companies and 20 group-disjoint folds (five repeats of four folds; 60 training / 20 validation companies per fold). Two arms produced 40 fits and 800 out-of-fold predictions. Vocabulary fitting remained within each training fold.

The unchanged model used TF-IDF unigrams/bigrams and balanced logistic regression (C=1), with the six weighted indicators. Ranking used P(Medium)+3P(High), gains 0/1/3 and expected tie credit.

## Recorded development results

These are means across the existing evaluation folds, not H14 results.

| Metric | Existing model | Buyer-aware candidate |
|---|---:|---:|
| Macro F1 | 0.5820848921 | 0.5919962729 |
| Relevant-company precision | 0.7978793743 | 0.7847765006 |
| Relevant-company recall | 0.8192307692 | 0.8423076923 |
| Medium recall | 0.3833333333 | 0.4083333333 |
| Precision@10 | 0.8350000000 | 0.8350000000 |
| NDCG@10 | 0.8739597276 | 0.8736858816 |

The gate fixed before the run required strictly higher macro F1 and NDCG@10, with no decline in Precision@10 or Medium recall. The candidate failed because NDCG@10 decreased. Precision@10 is equal within floating-point tolerance.

The NDCG difference is tiny and is not evidence of meaningful deterioration; it also does not satisfy the required improvement. Classification recall improved, while precision declined. Repeated folds are dependent, the development set has been used repeatedly, and no statistical superiority is claimed.

## Validation recorded in the preceding session

The baseline reproduced the saved corrected-model probabilities exactly (maximum absolute difference 0.0). Independent calculations checked all 800 prediction records, confusion/F1, precision/recall, tie-aware Precision@10 and NDCG, with mean agreement within 1e-12. Audit margins matched saved log-probability ratios. These checks were reported as passing before workspace access was lost; they have not been rerun for this summary.

## Decision and follow-through

Keep the existing model and preserve H14 as the first frozen test result. Do not promote this mixed candidate or request another labeling batch on the strength of it.

Recover or rerun the exact experiment and save its scripts, full predictions and verification outputs before treating this summary as independently reproducible. Future reviews should retain the familiar format, include company website links beside names, and explain their sampling purpose upfront. A targeted Unum-focused review must be distinguished from the broad archive test; prior reviews and ratings remain part of the project record.
