# First trained relevance classifier

**Exploratory nested cross-validation · one reviewer · 47 labeled companies.**

This experiment trains a TF-IDF/logistic-regression classifier. Three outer folds keep each evaluation company and linked evidence outside its training fold. Three inner folds choose regularization and unigram/bigram features using macro F1. Vocabulary and IDF are fitted inside each training fold. No thresholds were adjusted after observing the outer results.

| Model | Precision (medium/high) | Recall (medium/high) | F1 (medium/high) | Macro F1 (3 classes) | Accuracy |
|---|---:|---:|---:|---:|---:|
| Frozen keyword baseline | 66.7% | 7.7% | 13.8% | 24.7% | 44.7% |
| Trained classifier, out-of-fold | 57.7% | 57.7% | 57.7% | 40.5% | 42.6% |
| Training-fold majority | 0.0% | 0.0% | 0.0% | 20.6% | 44.7% |

A trivial policy recommending all 47 records has 55.3% precision, 100% recall and 71.2% binary F1. Its F1 exceeds the classifier's, but it eliminates no review work. Broad F1 alone cannot establish useful sourcing performance.

The classifier finds 15 of 26 medium/high records and selects 11 low-relevance records. Keywords find 2 of 26 and select 1 low-relevance record. Three-class macro F1 improves, while exact accuracy and broad precision decrease. The model is not ready to replace live search.

Broad relevance combines medium and high. Classifier decisions use the most likely of low/medium/high, then collapse medium/high for binary metrics. These are not metrics for confirmed early-stage funding eligibility.

## Confusion matrix

Rows are your labels; columns are out-of-fold classifier predictions.

| Actual / predicted | Low | Medium | High |
|---|---:|---:|---:|
| low | 10 | 5 | 6 |
| medium | 6 | 3 | 4 |
| high | 5 | 1 | 7 |

## Fold results

| Fold | Training | Evaluation | Selected C | N-grams | Outer macro F1 |
|---|---:|---:|---:|---|---:|
| 1 | 30 | 17 | 0.1 | (1, 1) | 45.9% |
| 2 | 32 | 15 | 10.0 | (1, 1) | 40.0% |
| 3 | 32 | 15 | 0.1 | (1, 1) | 33.3% |

## Ranking quality

Rank by expected relevance gain: P(medium) + 3 × P(high). Scores are not calibrated investment probabilities. Ranking metrics average over tied scores.

| Outer fold | Model | Pool | Broad Precision@10 | Broad Recall@10 | Graded NDCG@10 |
|---|---|---:|---:|---:|---:|
| 1 | keywords | 17 | 56.2% | 56.2% | 0.424 |
| 1 | classifier | 17 | 60.0% | 60.0% | 0.511 |
| 2 | keywords | 15 | 55.0% | 68.8% | 0.693 |
| 2 | classifier | 15 | 60.0% | 75.0% | 0.823 |
| 3 | keywords | 15 | 56.9% | 71.2% | 0.615 |
| 3 | classifier | 15 | 40.0% | 50.0% | 0.538 |

No outer fold has 20 records, so within-fold @20 is unavailable. JSON also provides pooled out-of-fold @10/@20 as secondary diagnostics: those combine scores from different fitted models and do not represent a single deployed model. Recall is relative to this reviewed pool, not the market.

## Data and limits

- Human grades: 21 low, 13 medium, 13 high; three unknowns excluded from training and evaluation.
- Descriptions: 42 of 50 sourced; 40 of 47 usable labels have descriptions. Seven labeled records retain only original source text.
- 47 evidence groups. Shared source/headline/description and normalized-name matches stay together. This does not guarantee all aliases have been resolved.
- The snapshot was researched after labels existed and can postdate the funding window; cross-validation cannot remove this collection bias.
- One reviewer, a quota sample, sparse excerpts and missing rationales limit generalization. Fold differences are not confidence intervals; no statistical superiority is claimed.
- Submitted strategic labels are preserved even when broader than the written insurance thesis. Stage, funding recency and amount accuracy need separate checks.
- The final research model is fitted on all 47 labels after grouped parameter selection. Its training predictions are not reported as performance, and it is not connected to live search.
- All 50 calibration identities must stay out of the future untouched test set. Add fresh labels without showing predictions, then evaluate the frozen model.

## Reproduce

```bash
python -m unittest discover -s research/tests -p "test_r1_classifier.py" -v
python research/scripts/train_r1_classifier.py
```

Dependencies: Python 3.12, NumPy and scikit-learn 1.8.0. The outputs include full input text, source links, predictions, fold memberships, input hashes and a portable JSON model. No network is used during training.

Method references: [Nested CV](https://scikit-learn.org/1.8/auto_examples/model_selection/plot_nested_cross_validation_iris.html), [TF-IDF](https://scikit-learn.org/1.8/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html).

## Error review

Examples from the saved out-of-fold predictions; original labels are unchanged.

| Company | Your label | Model prediction |
|---|---|---|
| Health Professionals Alliance Inc. | medium | low |
| French insurtech Panora | low | high |
| Fisent Technologies | high | low |
| Athene | high | low |
| Glycotest Inc. | medium | low |
| CORGI INSURANCE SERVICES, INC. | high | low |
| Integral | low | medium |
| Huskeys | low | high |
| KALEIDOSCOPE VENTURES, INC. | low | medium |
| Teal Health | low | medium |

Review business context and missing text before changing labels or rules. Future labels should use a consistent definition of relevance. All predictions and source links are preserved in metrics.json.
