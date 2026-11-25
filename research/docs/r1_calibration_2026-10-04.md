# First single-reviewer calibration

The frozen keyword baseline identifies only 2 of the 26 companies the reviewer considered highly or somewhat relevant. This is an exploratory diagnostic on 47 labeled companies, not a final held-out evaluation or evidence of real-world sourcing performance.

## Review and protocol

On October 4, 2026, the user requested one human reviewer. The original 50 submitted judgments are retained unchanged in `research/data/labels/r1_2026-10-04.json`. There are 13 high, 13 medium, 21 low and 3 insufficient-information relevance judgments. The 3 unknown cases are excluded from metric denominators, not counted as negatives. The original source workbook remains unchanged.

This note supersedes the second-reviewer requirement for this pilot. The user has elected a single-reviewer study; inter-rater agreement cannot be estimated. This is a departure from the earlier proposal's second-reviewer subset, and the final report must disclose that change and its potential reviewer bias. No synthetic reviewer labels or fabricated agreement statistics are permitted. Older R2 packets remain historical artifacts, not prerequisites for this run.

The workbook's reason, selected evidence URL, reviewer-name and review-date cells are blank. Submission establishes authorship but not a review date or proof that each source was consulted. The workbook's existing completion formula therefore still reports Pending. Submitted labels can support exploratory relevance calibration; stage and funding eligibility cannot yet serve as verified ground truth.

The sample is enriched: 20 SEC candidates, 20 insurance-query news candidates and 10 broader news controls. It is not a random sample of the venture market. Its identities and aliases must remain excluded from final held-out testing, including the three unknown cases. A future test set can also use the same human reviewer, with model predictions hidden and labels frozen before evaluation.

## Frozen baseline and inputs

Baseline and thesis come from GitHub commit `c28c2532c2c753e129de17c1b2ae5e3863e7a61c`, using `life-health-0.3`. Keywords, weights and thresholds were not tuned. Preferred stages end at Series B; stage weight is zero. The feature adapter concatenates distinct supplied source headlines and SEC industry fields within each Review ID. It does not include review judgments, review notes, quality flags, assistant summaries or newly researched evidence. These sources are sparse and not independently verified business descriptions.

## Results

| Measure | Result | Definition |
|---|---:|---|
| Three-class accuracy | 44.7% | Exact low/medium/high agreement |
| Majority-class accuracy | 44.7% | Always predict low |
| Macro F1 | 0.247 | Equal-weight average across low/medium/high |
| Broad relevance precision | 66.7% | 2 relevant among 3 predicted medium/high |
| Broad relevance recall | 7.7% | 2 found among 26 human medium/high |
| Broad relevance F1 | 0.138 | Harmonic mean of broad precision and recall |
| High-relevance recall | 0% | No company reaches the high threshold |
| Tie-averaged Precision@10, high relevance | 35.3% | Expected fraction high across arbitrary equal-score ordering |
| Tie-averaged Recall@10, high relevance | 27.2% | Expected fraction of the 13 high items retrieved |
| Tie-averaged NDCG@10 | 0.422 | Grades 0/1/2, exponential gains 0/1/3, log2 discount |

Confusion matrix, rows = human and columns = predicted, ordered low/medium/high:

| Human label | Predicted low | Predicted medium | Predicted high |
|---|---:|---:|---:|
| Low | 20 | 1 | 0 |
| Medium | 12 | 1 | 0 |
| High | 12 | 1 | 0 |

43 of the 47 scorable companies tie at zero. The deterministic ID-based top ten happens to contain 5 high items, but this 50% Precision@10 largely depends on arbitrary ordering and is not the headline result. The report uses tie-averaged ranking metrics instead. The full JSON provides both variants at K=5,10,20, per-class metrics, every score, matched keyword and model input.

## Evidence resolution, separate from human judgments

These are assistant source checks, not a second independent human review. They do not alter relevance labels or the evaluated model input.

| Company | Original stage | Evidence-supported assessment | Source |
|---|---|---|---|
| REGENT Craft | Later stage | Series B, announced August 27, 2026. $240M includes equal portions of equity and debt, not $240M equity. | [Company release](https://www.regentcraft.com/news/regent-secures-240-million-series-b-funding-to-scale-seaglider-manufacturing-and-transform-maritime-mobility) |
| Venus Aerospace | Later stage; outside window | Series B, company release dated July 8, 2026, inside the frozen June 30–September 27 window. | [Company release](https://www.venusaero.com/newsroom/venus-aerospace-raises-91m-series-b) |
| Encore AI | Later stage | Series A; company news page dated July 29, 2026 (embedded article date July 28; both within window). | [Company news](https://www.gainencore.ai/news/encore-ai-lands-30m-to-turn-customer-conversations-into-revenue) |
| Metropolitan Tower Life Insurance Co | Series B or earlier | Established MetLife subsidiary. Outside the early-stage venture scope under the supplied rubric; inference from its stated ownership and operating history. A Form D does not establish a startup round. | [MetLife](https://www.metlife.com/retirement-and-income-solutions/structured-settlements/) |

For Glycotest, 410 Medical, 5th Medical, Strucvue Medical and AAI Management Aggregator, the supplied evidence does not establish the submitted early-stage classification. Their factual stage assessment remains Unknown pending corroboration. This is not proof they are later-stage businesses. SEC filing dates and cumulative amounts sold cannot establish a recent venture round or an open raise. Other stage and recency labels have not undergone comprehensive fact-checking; no combined funding-eligibility metric is reported.

## Next experiment

Gather permitted, dated company descriptions with source links using the same collection procedure for positives and negatives. Freeze those texts before comparing keyword, TF-IDF/logistic-regression and embedding methods. Use company-level cross-validation only for exploratory calibration; 47 labels and provisional identities do not support a strong final performance claim. Any threshold or prompt tuning on this batch must be disclosed. Reserve a new, untouched company-level sample for final evaluation and have the user label it without seeing model output.

## Reproduce

From the repository root, with the research dependencies installed:

```bash
python research/scripts/evaluate_r1_calibration.py
python research/tests/test_r1_calibration.py
```

Metrics include the label, thesis and baseline hashes and the sklearn version. The evaluation tests independently verify tie handling, unknown-label exclusion, and that reviewer-label changes cannot affect feature scores.
