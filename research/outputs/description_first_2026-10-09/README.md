# Error analysis and one description-first revision

Completed October 9, 2026. This is an exploratory development experiment on previously inspected data, not a fresh test. All human labels are preserved, including Numerant = Medium. Five Unknowns remain excluded from training and headline metrics, and all 100 reviewed companies remain excluded from any future test.

## Findings before the revision

The original TF-IDF selection procedure made 38 exact-class errors among 95 known labels. It correctly identified only 2/22 Medium labels: 11 were predicted Low and nine High. The MiniLM classifier correctly identified 3/22 Medium labels; the separately audited Qwen run identified 0/22. Medium remains a shared weakness, not a problem solved by switching model families.

Among the 80 known-label rows with sourced descriptions, the original TF-IDF made 32 exact errors; among the 15 without descriptions, it made six. Both are 40% error rates. Missing descriptions therefore do not explain all errors, and these small nonrandom groups cannot establish the causal effect of enrichment.

Frozen source examples suggested two possible issues: financing headlines may contain misleading incidental terms (STARTRADER client-fund insurance and a Morgan Stanley price-target update), and some historical judgments require context absent from the supplied description. For example, Numerant has no sourced description; some High labels have generic enterprise or consumer-health text rather than an explicit insurer workflow. These are evidence/rubric questions, not automatic reasons to relabel companies. Company descriptions and financing facts were not independently rechecked in this experiment.

## The single change

When a sourced, nonblank company description exists, use the SEC industry field plus that description and omit the headline. Otherwise use the exact original text. This changed inputs for 82/100 rows, including 80/95 known-label rows. It did not fetch new information, change labels, exclude difficult known cases or rewrite descriptions.

The local protocol was written before candidate fitting; it is not external preregistration. It specified the unchanged TF-IDF feature-family/regularization search, the same three outer/three inner company-grouped folds, and macro F1 as the primary development metric. Hyperparameters and vocabularies remain training-fold-only. The original probabilities first reproduced within absolute tolerance 1e-10. Designing this revision after inspecting development errors means that nested cross-validation is still exploratory and does not provide an untouched evaluation.

## Results and tradeoffs

| Metric | Original TF-IDF | Description first |
|---|---:|---:|
| Three-class macro F1 — primary | 46.5% | 49.9% |
| Exact accuracy | 60.0% | 60.0% |
| Medium correct | 2/22 | 4/22 |
| Medium F1 | 13.8% | 25.0% |
| Broad precision | 72.2% (26/36) | 65.6% (21/32) |
| Broad recall | 61.9% (26/42) | 50.0% (21/42) |
| Broad F1 | 66.7% | 56.8% |
| Mean Precision@10 | 73.3% | 66.7% |
| Mean Recall@10 | 52.4% | 47.4% |
| Mean NDCG@10 | 0.586 | 0.604 |
| Mean Precision@20 | 56.7% | 56.7% |
| Mean Recall@20 | 81.4% | 81.1% |
| Mean NDCG@20 | 0.713 | 0.715 |

Broad relevance combines Medium and High. Ranking averages use three separate pools of 32, 32 and 31 companies, with ties averaged and NDCG gains Low/Medium/High = 0/1/3. These are not a single global top-30, market-wide recall or calibrated investment probabilities.

The revision raised macro F1 by 3.4 percentage points, but broad recall fell by 11.9 points. It fixed 10 original exact errors and introduced 10 new ones, leaving 38 total. It corrected Penelope Health from Low to High and STARTRADER from High to Low; Morgan Stanley remained a false positive (High to Medium). These examples were selected before candidate fitting; the complete error list is retained, including new errors and unchanged failures.

Original per-fold macro F1 was 0.477, 0.488, 0.417; revised values were 0.444, 0.589, 0.461. The improvement was not uniform across folds. No confidence, significance, or overall-superiority claim is made.

## Decision

Under the prespecified primary-metric rule, description first qualifies as an improved **development classification candidate**, not a final winner. The hypothesis did not deliver an overall sourcing improvement: the original model retains higher broad precision/recall and Precision@10. Preserve both experiments and keep the original operational reference; do not replace live search based on this result. This interpretation does not retroactively change the primary endpoint or erase the improved macro F1.

The final portable revision artifact is stored for reproducibility only. It was refitted on all 95 known development labels; its training predictions are not reported as test accuracy. The original trained artifact and all earlier reports are untouched.

## Reproduce and inspect

- `report.html`: visual comparison, confusion matrices, examples and limitations.
- `metrics.json`: overall, per-class, per-fold and subgroup results; feature selections and provenance.
- `predictions.json`: all 95 out-of-fold original/revised probabilities, grades and ranking scores.
- `error-analysis.json`: the complete union of disagreements, source links, original/revised text and original-method context.
- `revision-model.json`: full-development portable fit and exact preprocessing policy, not deployed.
- `protocol.json` and `manifest.json`: unchanged run protocol and hashes.

```bash
python -m unittest discover -s research/tests -p test_description_first.py
python research/scripts/evaluate_description_first.py --output research/outputs/description-first-reproduction
```

The output directory must be new. Four checks passed for input/label isolation, safe fallback, all saved file hashes, reproduction of original probabilities, independent classification arithmetic, per-fold ranking arithmetic, preserved labels/groups, portable-model execution and error-change counts. The run also checked the exported model against its fitted estimator to tolerance 1e-12. No encoder, paid API, network call or Mac action was needed.

## What happens before another review packet

Keep the fresh-company test untouched. Decide and freeze the exact final comparison in a prospective protocol revision, including any new similarity or description-first method; complete the existing final MiniLM head and fresh-test adapter gates; then select and freeze previously unseen companies before blinded human review. The October 8 protocol is preserved, and this experiment has not selected a new sample or declared final-test readiness. The broader proposal still needs additional labels toward its approximate 300-company target, extraction/duplicate/factuality audits, measured review time, results-page integration and final report/presentation. One reviewer remains a disclosed limitation.
