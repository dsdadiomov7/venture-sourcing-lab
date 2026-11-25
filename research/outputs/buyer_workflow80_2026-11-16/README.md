# Buyer-aware workflow experiment: mixed result, no model replacement

The single candidate improves classification modestly but does not improve ranking. Retain the existing frozen model and this negative/mixed result. No further variants were tried, and H14 was not rescored or used as training data.

| Development metric | Existing model | Buyer-aware flag | Change |
|---|---:|---:|---:|
| Macro F1 | 0.5821 | 0.5920 | +0.0099 |
| Medium recall | 38.33% | 40.83% | +2.50 percentage points |
| Relevant-company recall | 81.92% | 84.23% | +2.31 percentage points |
| Relevant-company precision | 79.79% | 78.48% | −1.31 percentage points |
| Precision@10 | 83.50% | 83.50% | unchanged |
| NDCG@10 | 0.87396 | 0.87369 | −0.00027 |

The strict gate required improved macro F1 and NDCG@10 with no reduction in P@10 or Medium recall. It fails because NDCG@10 decreased; P@10 is equal within floating-point precision. The tiny ranking difference is not evidence of a meaningful deterioration, but neither is it evidence of improvement.

## Design and checks

Same 80 development companies and existing ratings, five repeats of four group-disjoint folds, full-text TF-IDF and logistic regression, .25 indicator weight. Only the corporate-workflow indicator changed; its value changed for 20 of the 80 descriptions. Two arms × 20 fits = 40 fits, with 400 out-of-fold predictions per arm. Each vocabulary and IDF was fitted only on its training fold. Baseline probabilities reproduced the saved v4 predictions within 1e-10. Independent verification reconstructed confusion matrices, F1, precision/recall and tie-aware ranking metrics from saved predictions.

`protocol.json` records the pre-run specification and hashes; `feature-changes.json` records every changed flag; `metrics.json` retains per-seed outcomes and paired differences. Repeated folds are dependent, these data have already informed model development, and the rule was proposed after H14 inspection. No statistical-significance or independent-generalization claim is made. Neither descriptions nor ratings were changed. H14 results remain intact.

## What this means for the project

A broader keyword flag alone is not enough to justify replacing the model. The audit suggests that customer/workflow representation and generalization across enterprise use cases need attention. A semantic representation comparison on development data is a reasonable next hypothesis, but has not been run in this task. Do not tune thresholds against the H14 mistakes or call a post-H14 result a fresh test.

No additional company-rating batch was requested from David at this point: the candidate failed its gate, so another review would not yet validate a demonstrated improvement. Once a candidate is ready, prepare a smaller explicitly targeted Unum review using the familiar layout, visible verified website links and upfront explanation of the selection purpose. Its targeted sampling must be reported separately from broad archive screening.

## Reproduction

`compare_buyer_workflow80.py` refuses to overwrite its first result. Run `python research/scripts/verify_buyer_workflow80.py` to verify the saved predictions and metrics without refitting. The diagnostics and experiment are ready locally. Repository synchronization requires the additional user approval requested after automatic review treated the prior H14 upload permission as applying only to that earlier payload.
