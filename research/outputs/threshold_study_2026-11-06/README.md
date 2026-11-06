# Threshold selection and false-positive audit

36 development companies; 10 repeated four-fold outer splits; threshold chosen from three-fold inner out-of-fold predictions using F0.5. Each outer validation company is excluded from all fitting and cutoff selection for its prediction.

| Model | Cutoff | Precision | Recall | F1 | F0.5 | False positives | False negatives |
|---|---|---:|---:|---:|---:|---:|---:|
| original_binary | fixed | 59.2% | 85.7% | 70.0% | 63.1% | 12.4 | 3.0 |
| original_binary | selected | 58.4% | 65.7% | 61.0% | 59.1% | 10.0 | 7.2 |
| structured_binary | fixed | 59.2% | 84.3% | 69.4% | 62.9% | 12.2 | 3.3 |
| structured_binary | selected | 60.3% | 66.7% | 62.6% | 61.0% | 9.3 | 7.0 |
| original_graded | fixed | 58.3% | 100.0% | 73.7% | 63.6% | 15.0 | 0.0 |
| original_graded | selected | 57.5% | 74.3% | 63.6% | 59.5% | 11.7 | 5.4 |
| structured_graded | fixed | 58.3% | 100.0% | 73.7% | 63.6% | 15.0 | 0.0 |
| structured_graded | selected | 57.0% | 73.3% | 63.1% | 59.0% | 11.7 | 5.6 |

Counts are mean per 36-company repeat, not counts of independent companies. Fixed means 0.5; selected means inner-fold selection on the fixed grid 0.5–0.9. Precision is zero when nothing is selected. F0.5 favors precision; this choice was frozen before this run.

## Repeated original-binary false positives

| Company rated Low | False-positive splits / 10 | Frequent positive model terms |
|---|---:|---|
| Ando | 10 | agents, systems, workplace, ai |
| Axle | 10 | policy, coverage, documents, employers |
| ClearOffice Inc. | 10 | workflows, tools, document, services |
| Complaion | 10 | managing, compliance, provides software, tracks |
| Cookie Finance, Inc. | 10 | describes, provides, financial, human |
| EliseAI | 10 | inquiries, voice, healthcare, health |
| Heron | 10 | information, systems, policy, submission |
| Kastle | 10 | provides ai, ai, requests, servicing |
| Miter | 10 | benefits, specific, hr, combines |
| Pathwork | 10 | provides ai, health, ai, ai software |
| Prodoc AI | 10 | ai, systems, existing, agents |
| Charter Space | 7 | describes, operations, brokerage, describes insurance |
| Twenty Technologies, Inc. | 7 | operations, use, develops, workflows |

Terms are exact linear-model contributions in the folds where the company was excluded from training; they are not verified explanations of business fit. Correlated terms and the intercept also matter. Full decompositions are saved.

## Limits

This is development work prompted by earlier inspection of the same outer data, not an untouched test. The original keyword baseline on these companies was precision/recall/F1 76.2%; no keywords were edited here. No source text, reviewer label, classifier, or ranking score was changed. Thresholds change selection, not ranking quality. The sample is small, selected, and single-reviewer; repeated splits are dependent. No new final model or deployment cutoff has been selected. Preserve the historical F1/U5/H8 results.
