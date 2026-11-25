# Company descriptions and baseline evaluation

The user requested company descriptions from official websites or LinkedIn and presentation-ready precision/recall results. This research update attempts all 50 submitted companies and sources short excerpts for 42. Eight remain explicitly missing or unresolved. It does not change the live site.

## Description protocol

The supplied names, source links and headlines are identity anchors. Official company pages are preferred; public company LinkedIn descriptions are also permitted. Search fallback is used for opaque Google News URLs. This is manual research, not an automated recurring enrichment collector. It does not claim that every original URL resolved directly.

Each record stores its review ID, exact source URL, retrieval date (2026-10-05 UTC), whitespace-normalized verbatim excerpt, truncation flag, identity note, original-evidence reference and text hash. Excerpts are capped at 25 words. They are selected from available company overviews or product descriptions, not a standardized first-paragraph crawl. Company claims are not independently verified. Collection occurred after labels were available, so it is not a blinded experiment.

Descriptions are current retrieved text, not archived point-in-time records for the June 30-September 27 funding window. This temporal limitation must accompany every presentation of the results.

### Coverage

| Group | Sourced | Total |
| --- | ---: | ---: |
| All reviewed companies | 42 | 50 |
| SEC-origin | 12 | 20 |
| News-origin | 30 | 30 |
| Low relevance | 16 | 21 |
| Medium relevance | 12 | 13 |
| High relevance | 12 | 13 |
| Unknown relevance | 2 | 3 |

Missing: Elevationshot; 5th Medical; Strucvue Medical; Mycelia Movement; Endoscopy Center of West Central Ohio; AAI Management Aggregator; Kaleidoscope Ventures; Fresenius Medical Care North Dallas. Missing records remain null rather than receiving directory/news prose or descriptions from namesakes or a generic parent company.

Notable identity distinctions: Convex is the software backend company whose official announcement matches the $57M Series B, not the insurance group. Flourish is the youth mental-health provider at flourish.health, not the infusion provider at flourishhealth.com. Blue Ocean is EnTrust Global's investment strategy. SoundHealth and Assured are separate businesses appearing in one original headline.

## Frozen comparison

The existing life-health-0.3 keywords, weights and thresholds are unchanged. No model fitting or tuning occurs. The evaluator adds only the excerpt through `product_description`; labels, identity notes, missing reasons and newly researched funding facts are never features.

All 47 known relevance grades are evaluated in both conditions. The 3 insufficient-information records are excluded, never treated as negatives. Unsourced rows retain original headline/SEC-industry inputs. A second paired comparison uses only the same 40 scorable companies with descriptions.

| Metric | Original | With excerpts |
| --- | ---: | ---: |
| Broad precision | 66.7% | 66.7% |
| Broad recall | 7.7% | 7.7% |
| Broad F1 | 13.8% | 13.8% |
| Three-class accuracy | 44.7% | 44.7% |
| Three-class macro F1 | 24.7% | 24.7% |
| Broad Precision@10, tie-averaged | 62.1% | 62.1% |
| Broad Recall@10, tie-averaged | 23.9% | 23.9% |
| Graded NDCG@10, tie-averaged | 0.422 | 0.422 |
| Broad ROC-AUC | 0.531 | 0.531 |
| Broad average precision | 0.563 | 0.563 |

Broad relevant means either somewhat or highly relevant. Confusion counts: TP=2, FP=1, FN=24, TN=20. No company is predicted highly relevant. Precision is zero by reporting convention when there are no positive predictions; it is not evidence of a precisely estimated rate. Positive prevalence is 26/47=55.3%; always-low accuracy is 44.7%.

No scores changed: these short excerpts introduced no additional matches to the frozen keyword dictionary. The test suite verifies that descriptions actually enter scoring. This result diagnoses this snapshot and model; it does not prove that richer descriptions or semantic retrieval cannot help.

Covered-only comparison: n=40, TP=2, FP=1, FN=22, TN=15; precision 66.7%, recall 8.3%, F1 14.8%, unchanged. Do not confuse this denominator with the full 47.

Forty-three companies tie at zero. The headline ranking metrics average over permutations inside ties rather than relying on arbitrary ID order. Graded NDCG uses gains 2^grade-1 and logarithmic discount. ROC-AUC and AP use raw scores, not probabilities. AP is scikit-learn's non-interpolated average precision, not trapezoidal PR-AUC.

## Presentation and limitations

Use this as exploratory calibration, not held-out performance or a trained ML success claim. One reviewer is retained at the user's request. Inter-rater agreement cannot be estimated. Rationale and reviewer-selected URL fields were blank. Identity matches remain analyst judgments. Coverage is worse for SEC-origin companies, and the quota sample does not represent the full funding market.

Stage eligibility and funding recency remain separate from relevance. SEC amounts sold do not establish a round size, a venture stage, or a currently open raise. This update does not overwrite the submitted labels or claim to finish factual adjudication.

Next: establish a richer, consistent description collection protocol; resolve missing identities where possible; compare semantic retrieval with the frozen baseline. Tune only on calibration data. Keep these 50 companies outside the fresh company-level holdout used for final performance reporting.

## Reproduce

From repository root (scikit-learn 1.8.0 used):

```bash
python research/scripts/build_description_snapshot.py
python research/scripts/evaluate_description_comparison.py
python -m unittest discover -s research/tests -v
```

Eight tests pass. The original evaluator without descriptions reproduces the previous metrics exactly. The comparison output includes the full feature/prediction records, source coverage, paired metrics, threshold points, and input SHA-256 fingerprints.

Optional PDF: install ReportLab and make DejaVu Sans TTF fonts available under `/usr/share/fonts/truetype/dejavu`, or adjust the font directory in the report script for your OS.

```bash
python research/scripts/build_professor_report.py --output output/pdf/venture-sourcing-evaluation.pdf
```

Metric references: [precision, recall and F1](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.precision_recall_fscore_support.html), [average precision](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html), [NDCG and ties](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.ndcg_score.html).
