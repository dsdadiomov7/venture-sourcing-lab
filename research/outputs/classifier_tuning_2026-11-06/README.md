# Nested classifier tuning

12 fixed candidates: regularization C=0.1/1/10, unigrams vs unigrams+bigrams, balanced vs unweighted classes. Each outer split selects using three-fold inner macro F1, then refits and scores its nine excluded companies. Same 36 development companies and 40 outer folds.

| Approach | Macro F1 | P@10 | NDCG@10 | Within-fold NDCG@3 |
|---|---:|---:|---:|---:|
| reference | 40.7% | 70.0% | 68.6% | 65.4% |
| nested_tuned | 43.7% | 73.0% | 64.7% | 65.2% |

Macro F1 evaluates three classes and is not comparable with earlier binary F1. Ranking uses expected gains High=3/Medium=1/Low=0. P@K combines High/Medium. K=10/20 pooled rankings mix fold-specific models; within-fold top-three is separately reported. Repeats are dependent, ranges are not confidence intervals, and model design followed prior inspection of this development sample. The final test remains untouched; no claims of population improvement or deployment readiness. No source/label changes, feature-engineering revision, threshold search or encoder fine-tuning occurred.
