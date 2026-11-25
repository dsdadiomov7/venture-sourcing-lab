# Unum frozen evaluation, October 14, 2026

The returned workbook contains 50 complete labels: 10 Medium, 39 Low, 1 Unknown, no High. All labels and notes were preserved. No evidence text or identity changed; 16 Excel LONGTEXT formula rewrites preserved the same URL strings. Labels were frozen and fetched back from GitHub before model scoring at commit a5c93447b7b73a22fbe06942e063b98642ebb0c0.

| Method | Relevant found / 10 | False positives | Precision | Recall | Binary F1 | P@10 |
|---|---:|---:|---:|---:|---:|---:|
| New Unum rules + ML tie-break | 1 | 1 | 50.0% | 10.0% | 0.167 | 20.0% |
| Earlier trained TF-IDF | 6 | 7 | 46.2% | 60.0% | 0.522 | 30.0% |
| Keywords | 1 | 0 | 100.0% | 10.0% | 0.182 | 33.2% |

Primary P@10 difference (new minus earlier ML) = -10 percentage points; paired stratified 95% bootstrap percentile interval = [-30, +20] percentage points, 2,000 resamples. No reliable improvement established. Keyword P@10 averages a large score tie and its classification precision is based on one positive prediction. NDCG@10 is 0.315, 0.288 and 0.421 respectively; not every metric moves in the same direction.

32/50 descriptions are available (9 SEC, 23 news). All methods abstain on the 18 missing descriptions, including 17 known-label rows. Unknown human labels are excluded, abstentions on known labels are not discarded. Eight of the new rules' nine false negatives have descriptions; the remaining miss is Arceus. Missing evidence alone therefore does not explain the recall problem.

All 10 positive labels are news-only. SEC has 24 Low and 1 Unknown. This is a sample finding, not proof SEC cannot yield relevant companies. No High labels means no test of High-class recall. One reviewer, potential mixing of strategic preference/evidence uncertainty with public fit, and incomplete identities limit conclusions. Labels are not silently adjudicated. Previous tests used a different target/evidence; absolute before/after scores are not a controlled comparison.

The new rule layer is lexical, with the earlier classifier as a within-tier tie-break. It is not a newly trained model. No models were retrained, no rules changed, no website deployed. Preserve this first result. Future changes need development data and another untouched test.

Files: report.html (standalone report with embedded figure), comparison.svg (exportable scientific figure), metrics.json (full frozen metrics), predictions.json (first predictions), manifest.json (input hashes), verification.json (independent calculation checks).

Verification reruns metrics from saved predictions only. It does not rerun model scoring. Reproduction code: research/scripts/import_unum_fresh_labels.py, evaluate_unum_fresh.py (previously frozen), verify_unum_fresh_results.py, report_unum_fresh_results.py. The uploaded workbook remains in its original private file record; its SHA-256 is saved with labels. No reviewer note is inserted into model inputs.
