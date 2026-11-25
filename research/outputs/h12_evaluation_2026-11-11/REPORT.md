# H12 unseen-company evaluation — November 11, 2026

The refinement reduced false positives but failed to retrieve the three companies the reviewer considered relevant. It should not be promoted on these results.

28 human answers were validated and frozen in GitHub commit 8e927306be2ceae73b3a641c3ae2de91837fb0f0 before any H12 scoring. All ratings and notes were preserved. The judged, scored subset has 22 operating companies: 19 Low, 3 Medium, 0 High. Five unresolved records remain abstentions under the frozen evidence policy, including three the reviewer rated Low and two Unknown. One Low fund-interest rating is kept separate. No notes, names or labels entered model features; no fitting, threshold tuning or enrichment followed the answers.

| Metric | Original TF-IDF baseline | Refined candidate |
|---|---:|---:|
| Relevant companies found by classification | 0/3 | 0/3 |
| False positives | 7 | 3 |
| Binary precision | 0% | 0% |
| Binary recall | 0% | 0% |
| Precision@10 | 0% | 0% |
| NDCG@10 | 0.000 | 0.000 |
| Precision@20 | 15% | 10% |
| NDCG@20 | 0.335 | 0.234 |
| Fixed three-class macro F1 | 0.235 | 0.281 |
| Accuracy | 54.5% | 72.7% |

Accuracy is misleading here: an always-Low classifier would achieve 19/22 = 86.4% while missing every relevant company. The fixed three-class macro includes an absent High class with zero contribution, as declared; this sample cannot measure High-class recall. Ranking and classification are separate: ranking uses P(Medium)+3P(High), whereas class selection uses the largest class probability.

The keyword comparator predicted no relevant records (binary precision undefined; recall zero). Its tie-adjusted Precision@10 was 15% and NDCG@10 0.320. Those are expected values across tied scores, not a claim that a specific ordered top ten contained 1.5 companies. The unranked reference had expected Precision@10 13.6% and NDCG@10 0.291. Neither learned ranking beat these references in this small sample.

## Specific errors

| Company | Human rating | Candidate class | Candidate rank | Baseline rank |
|---|---|---|---:|---:|
| Bird.com | Medium | Low | 13 | 15 |
| Osavul | Medium | Low | 18 | 18 |
| Xcelerated Recovery LLC | Medium | Low | 21 | 20 |
| Beagle Labs | Low | High | 1 | — |
| Midcentury | Low | Medium | 5 | — |
| Snorkel AI | Low | Medium | 6 | — |

Reviewer notes suggest a mismatch between broad insurance/AI vocabulary and actual organizational applicability. Beagle's property-insurance focus was not useful to this reviewer, while potential disability-recovery and fraud-claims uses made Xcelerated Recovery and Osavul Medium. These proposed applications are reviewer hypotheses, not verified vendor capabilities. Bird's existing partnership note and Snorkel's stated lack of organizational need also show that the labels include strategic context. Preserve these judgments; do not silently relabel them or insert notes into descriptions to make this result look better.

## Next development step

Keep H12 as an inspected historical test, never an unseen test again. Clarify the target as Unum strategic use-case relevance versus generic capability relevance, preserving both where needed. Build a separate development batch with evidenced life/disability/benefits workflows and matched counterexamples from property insurance, provider care, robotics and generic AI infrastructure. Seek public evidence of actual workflows rather than extrapolating from industry names. Use only that development data to compare a workflow-aware model with the current baseline. Predeclare a new evaluation and test on different companies before replacing the live model.

This is a small, single-reviewer, source-balanced archive study with only three positive labels and no High labels, not a population estimate or a test of current fundraising eligibility. Descriptions were researched after the archived events. Manual evidence review and fund routing limit any end-to-end automation claim. Detailed source-stratum results, predictions, coverage, provenance and independent metric checks accompany this report. Website and collector unchanged.
