# Venture Sourcing Lab: what the new labels teach us

**October 14, 2026 · Exploratory development comparison · 24 companies · One reviewer**

Research question: can a description-based classifier prioritize companies with relevant organizational uses better than keyword monitoring?

The target now covers life/health insurance and employee benefits, with concrete transferable corporate workflows such as recruiting, technology and M&A. Labels are reviewer applicability judgments, not universal objective product facts. Funding eligibility is assessed separately.

## Comparison

Ten repeated four-fold, company-grouped cross-validation partitions. TF-IDF and logistic regression were fitted on training folds only. Fixed C=1, balanced classes, word unigrams/bigrams and a 0.5 decision threshold; no parameter search. Positive means High or Medium (13 companies), negative means Low (11). The classifier is binary, not a three-grade predictor.

Numbers below are mean percentages across the ten partitions. Keyword and always-review methods are deterministic and do not vary. The updated keyword rules were informed by these labels, so even cross-validation remains an exploratory comparison.

| Method | Precision | Recall | F1 | P@5 | R@5 | NDCG@5 |
|---|---:|---:|---:|---:|---:|---:|
| Always review | 54.2% | 100.0% | 70.3% | 54.2% | 20.8% | 31.9% |
| Original keywords | 57.1% | 30.8% | 40.0% | 50.0% | 19.2% | 44.9% |
| Updated keywords | 92.3% | 92.3% | 92.3% | 80.0% | 30.8% | 66.1% |
| TF-IDF + logistic regression | 53.3% | 84.6% | 65.3% | 64.0% | 24.6% | 57.1% |

The classifier's mean F1 differs from updated keywords by **-27.0 percentage points**. Its F1 ranges from **53.3% to 70.6%** across the ten partitions (SD 5.1 percentage points). This is split sensitivity, not a confidence interval or evidence of improvement on unseen companies.

The classifier also falls below the always-review baseline on F1 (70.3%). Its ranking offers some prioritization over random ties, but this experiment does not show a reliable learned screening advantage.

## What the metrics mean

- Precision: among companies flagged for review, the fraction you rated High or Medium.
- Recall: among all companies you rated High or Medium, the fraction flagged for review.
- F1: harmonic mean of precision and recall; 2PR/(P+R).
- P@K: expected relevant fraction in the top K; R@K: expected fraction of all 13 relevant companies captured there. Tied scores receive fractional expected credit, not arbitrary ID ordering.
- NDCG@K: discounted ranking quality relative to an ideal ranking, using gains High=3, Medium=1, Low=0 and tie averaging. High-rated companies near the top receive more credit.
- Pooled out-of-fold rankings mix scores from separately trained folds. metrics.json also reports average top-3 performance within each validation fold, where all scores come from the same model.

## Error analysis: the predetermined first partition

| Company | Your grade | Original keywords | Updated keywords | Classifier |
|---|---|---|---|---|
| Bevaya / Roots Automation | Medium | Skip | Review | Review |
| Heron | Low | Review | Skip | Review |
| Pace | High | Skip | Review | Review |
| Nayya | High | Skip | Review | Review |
| Pathwork | Low | Review | Review | Review |
| Converus AI, Inc. | Medium | Review | Skip | Review |
| Settle Data, Inc. | Medium | Skip | Review | Skip |
| ClearOffice Inc. | Low | Skip | Skip | Review |
| Cookie Finance, Inc. | Low | Skip | Skip | Review |
| Metaview | Medium | Skip | Review | Review |
| Twenty Technologies, Inc. | Low | Skip | Skip | Review |
| CuriousBox AI Inc. / ProdE | Medium | Skip | Review | Review |
| Charter Space | Low | Review | Skip | Review |
| Model ML | Medium | Skip | Review | Skip |
| Modulate | Medium | Skip | Review | Review |
| Deepslate | Medium | Skip | Review | Review |
| Complaion | Low | Skip | Skip | Review |
| Prodoc AI | Low | Skip | Skip | Review |
| Ando | Low | Skip | Skip | Review |

These are discrepancies against the saved applicability judgments, not proof that a company lacks a capability. No reviewer notes or private relationships were included in the model or this report. Errors were inspected after the fixed experiment; settings were not adjusted in response.

## Source-specific results: first partition

| Source | Companies | Relevant | Classifier precision | Classifier recall |
|---|---:|---:|---:|---:|
| SEC-containing | 8 | 4 | 50.0% | 75.0% |
| news-only | 8 | 3 | 33.3% | 66.7% |
| targeted-discovery | 8 | 6 | 75.0% | 100.0% |

First-partition classifier confusion counts: TN=2, FP=9, FN=2, TP=11. Rows in metrics.json are actual [Low, Relevant]; columns are predicted [Skip, Review].

## What we can and cannot conclude

- This run demonstrates an end-to-end supervised-learning experiment on sourced descriptions with company-separated validation, transparent baselines and saved predictions.
- It does not establish production improvement. Only 24 companies were purposefully selected; all five High labels come from targeted discovery. Repeating folds does not increase the number of independent companies.
- The scope and new keyword rules were developed after seeing the labels. Automated fold isolation prevents direct training leakage but does not remove analyst-level adaptation or selection bias.
- Medium combines several different corporate use cases. A small text classifier may over-rely on surface wording, while reviewer judgments may depend on context absent from public descriptions.
- D6 is excluded because its label semantics remain mixed. Older-scope labels were not pooled, and completed F1/U5 tests were not retrained on, rescored or changed.
- These results measure relevance, not extraction accuracy, SEC identity accuracy, recent funding or round-size correctness. Two filing-to-brand matches remain unresolved.
- Embeddings and local-LLM results from earlier studies retain their original scope. They were not rerun here and must not be shown as a directly comparable new-target experiment.

## Next research step

Freeze this target and candidate methods, obtain a genuinely new company sample with source and use-case diversity, and evaluate without changing the method after observing its labels. Expand underrepresented positive SEC/news and corporate-workflow examples in development separately. A later test should represent the actual sourcing population rather than hand-picked familiar companies. No further labeling is required to reproduce this run.

A final logistic-regression model was fitted on all 24 examples after cross-validation and saved as transparent JSON parameters. It is a research artifact, not a deployed model or a calibrated investment probability. It must not be evaluated on the same 24 training examples as evidence of generalization.

## Reproducibility

- Settings were saved before the run in commit 8cfe637abc611cd9d0a603548bc58846ee75d245; this is not preregistration before labels.
- Run `python research/scripts/compare_d7_applicability.py` using existing research dependencies. Output directories are immutable; use a clean checkout or a versioned output path to reproduce.
- metrics.json contains all ten repetitions and source slices; predictions.json contains all out-of-fold outputs; folds.json records membership; provenance.json records input hashes and runtime versions.
- model.json and model-terms.json contain the final development model and its descriptive term associations. manifest.json hashes the outputs.
- User-reported relationships and private review notes are excluded from report text, model inputs and model parameters.
