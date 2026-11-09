# Venture Sourcing Lab: progress and findings
**David Dadiomov · Northeastern University · November 9, 2026**

## Research objective
Develop an evidence-backed system for finding and ranking companies relevant to life and health insurance, employee benefits, and transferable corporate workflows. Combine SEC and news signals with sourced business descriptions. Evaluate whether learned models improve on simpler screening approaches while making uncertainty visible.

## Current research dataset
The current operating-company development set contains **68 reviewed companies: 23 High, 21 Medium and 24 Low**. An additional **10 investment entities** are tracked separately for fund-investment interest (3 Medium, 7 Low). These targets are separated because a venture fund may be strategically interesting without offering an operating product.

Company descriptions use Customer, Product, Workflow and Market fields, supported by company websites or filings. Reviewer ratings and notes are excluded from model inputs. The development sample is purposive and includes mature, public and acquired capability examples; it is not a list of confirmed recent early-stage raises. SEC securities sold are not treated as confirmed venture round sizes or proof that an offering remains open.

## Methods and evaluation
The baseline uses TF-IDF text features and multinomial logistic regression. A second version adds six interpretable business-evidence indicators. Error analysis motivated one further experiment: reduce the added indicators' weight from **1.0 to 0.25**, keeping descriptions, labels, classifier settings and validation folds fixed.

All three methods are compared on the same 68 companies with ten repeated four-fold partitions. Each fold fits the vocabulary and classifier on 51 companies and scores 17 excluded companies. The repeated partitions are dependent, and the latest hypothesis was selected after inspecting development errors. These are exploratory development estimates, not independent test results.

| Method | Relevance precision | Relevance recall | Three-class macro F1 | Precision@10 | NDCG@10 |
|---|---:|---:|---:|---:|---:|
| Text baseline | 81.0% | 87.3% | 64.9% | 79.8% | 0.884 |
| Text + full-weight indicators | 85.0% | 82.5% | 63.9% | 85.5% | 0.877 |
| Text + quarter-weight indicators | 83.2% | 88.9% | 65.9% | 83.0% | 0.901 |

**Definitions:** relevance combines High and Medium. Precision measures the relevant share of selected companies; recall measures the share of relevant companies selected. Macro F1 gives equal weight to the three relevance classes. Precision@10 measures relevant companies among ten ranked results. NDCG@10 rewards placing stronger relevance judgments earlier, using grades Low=0, Medium=1, High=3. Ranking metrics are averaged within 17-company validation folds, not computed on a global production top ten.

## What the experiments taught us
- **More features did not automatically help.** Full-weight indicators raised precision but reduced recall and overall classification performance. Reducing their weight yielded a modest gain over the text baseline: approximately 2.2 percentage points in precision, 1.6 in recall and 0.9 in macro F1.
- **Repeated errors are more informative than a single score.** The full-weight model missed Nayya in all ten repeats and Glean in seven. The quarter-weight version recovered binary relevance for both in all ten repeats, although Glean remained Medium rather than the reviewer's High. FinQuery and RiskScout were still missed in all ten repeats by the quarter-weight model. The refinement has not solved relevance judgment.
- **Some judgments require context beyond public descriptions.** Pathwork's saved Low rating contrasts with its life/health underwriting description, and every method predicted it relevant in every repeat. This may reflect unmodeled strategic preferences or label-definition ambiguity. The rating was preserved rather than changed to improve a metric.
- **Entity type and relevance are different tasks.** Investment vehicles should not automatically be labeled irrelevant; fund-to-fund interest requires its own target. Current separation is analyst-supported, not a validated automatic routing model.

## Earlier test result: an important limitation
The earlier H10 frozen candidate was evaluated on 30 source-balanced archive records, with 25 scorable and judged records and five abstentions. It achieved **41.7% precision, 62.5% recall, 36.3% three-class macro F1 and 30.0% Precision@10**. Its NDCG@10 was 0.197, below the keyword comparator's 0.347. This showed that development performance did not establish reliable ranking on that new batch.

H10 remains an unchanged historical test. Its failures informed subsequent hypotheses, but its labels were not used to fit these models. The current 68-company development scores are **not a before-and-after improvement over H10**: the samples, relevance distributions and evaluation designs differ. The quarter-weight candidate has not yet been tested on a new untouched sample.

## Progress against the project goals
Completed work includes a combined source research workflow, identity checks and evidence enrichment, single-reviewer labeling, text and earlier embedding/LLM experiments, repeated validation, a preserved historical test, error analysis and reproducible GitHub artifacts. The present report focuses on the latest controlled traditional-model comparison; it does not claim to compare every prior model under one protocol.

Outstanding work includes a fresh frozen-model test, broader and more representative labels, quantified extraction/deduplication quality, and a consolidated runtime/cost and final presentation package. The current development set does not meet the proposal's approximate 300-review goal. The sample includes one reviewer; no inter-rater reliability estimate is available. Source availability, incomplete company evidence, funding recency and stage verification remain distinct data-quality concerns.

## Next decision
Carry the quarter-weight version forward as a **candidate for a frozen test**, because it exceeded the baseline on both predeclared criteria for this experiment: macro F1 and within-fold NDCG@10. Freeze the implementation and evaluate a new untouched sample before claiming generalization or deploying it. Preserve both positive and negative findings in the final report.

The full audit, protocol, predictions, metrics and verification accompany this summary. No website deployment or protected-test rescoring occurred.
