# Direct thesis similarity — verified development results

Run October 9, 2026 on David's Mac, with the original saved MiniLM checkpoint, unchanged thesis and exact frozen company texts. All 100 vectors/scores, source-text hashes, original model-file hashes, 95 known labels, five excluded Unknown labels, three evaluation pools and saved baseline metrics were checked. Every cosine score and ranking metric was recomputed within absolute tolerance 1e-12; the HTML report reproduced byte-for-byte. This audits saved results, not an independent encoder rerun or source-factuality review.

## Findings

| Method | Precision@10 | Recall@10 | NDCG@10 | Precision@20 | Recall@20 | NDCG@20 |
|---|---:|---:|---:|---:|---:|---:|
| Keywords | 52.9% | 37.8% | 0.505 | 46.5% | 66.5% | 0.609 |
| TF-IDF selection | 73.3% | 52.4% | 0.586 | 56.7% | 81.4% | 0.713 |
| MiniLM + trained classifier | 73.3% | 53.1% | 0.633 | 56.7% | 81.1% | 0.731 |
| Direct thesis similarity | 66.7% | 47.8% | 0.635 | 51.7% | 73.4% | 0.680 |

These are unweighted means across three separate development pools of 32, 32 and 31 companies; not one global top-30 list. Medium and High count as relevant. NDCG uses gains 0/1/3. Ties are averaged. Small numerical differences are not evidence of statistical superiority.

Direct similarity found 20 relevant companies in the 30 combined top-10 slots, versus 22 for each trained procedure. Its Precision@10 exceeded keywords by 13.8 percentage points but trailed the trained procedures by 6.7 points. Its NDCG@10 was almost identical to MiniLM + classifier (difference about 0.002); at K=20 the trained embedding classifier had higher NDCG. The new method therefore supplies a useful comparison, not an overall winner or a reason to replace the current model automatically.

Direct similarity Precision@10 was 60%, 70%, 70% across the three folds, with NDCG@10 0.510, 0.738, 0.657. The variation and small pools limit confidence. This method does not fit on labels, but the thesis and corpus were developed in an already inspected research setting. These are still exploratory development findings.

## Classification and operational boundaries

There is no Low/Medium/High threshold or trained classification head in this method. Classification precision, recall, F1 and confusion matrices are not applicable; the metrics above measure ranking. Cosine similarity is not a calibrated probability. The existing TF-IDF, MiniLM-classifier and Qwen classification results remain separate and unchanged.

Recorded loading-plus-encoding time was 1.81 seconds on CPU, batch size 8, with a 256-token maximum sequence length. This is one local observation, not a timing benchmark or analyst time saved. API cost was zero; electricity/hardware cost, peak memory and analyst review time were not measured. Long inputs can be truncated by the encoder. Packages and checkpoint-file hashes are retained in metrics.json. The original classifier run did not retain all encoder runtime/package details, so matching model files alone does not prove identical inference software across runs.

One reviewer, small enriched sample, uneven description coverage and provisional identity matching remain limitations. Relevance is separate from verified financing. SEC securities amounts sold are not confirmed venture-round sizes or evidence that a company is currently raising.

## Files and reproducibility

- `report.html`: offline visual report, as uploaded. Open in a browser or print to PDF.
- `metrics.json`, `scores.json`, `manifest.json`: unchanged original uploaded bytes.
- `embeddings.compact.json`: original JSON values with whitespace removed. The verifier restores the exact original `embeddings.json` formatting and checks its uploaded SHA-256. No numeric values were rounded or changed.
- `verification.json`: original upload hash, runner commit/blob, all original file hashes, scope and verification results.

The user ran the original helper from commit `5255afbe7d81a454593dfce03ade680e4a2dbea1`. The later helper change only added discovery of the actual saved checkpoint directory. The uploaded helper hash matches the archived original code. The website and collector were not changed.

From the repository root:

```bash
python research/scripts/verify_thesis_similarity.py research/outputs/thesis_similarity_2026-10-09
```

The same verifier accepts the original uploaded ZIP. No model weights, network connection or inference API are required for these arithmetic checks.

## Next research milestone

This completes the development comparison for the proposal's direct company-to-thesis similarity method. It does not complete the broader proposal or the final test. Next, review development errors and document one focused improvement before freezing a prospective final-test protocol revision. The current October 8 protocol remains unchanged; including this method in the final test requires specifying the frozen thesis, checkpoint, scores and ranking endpoints before fresh-company selection. Continue with the outstanding classifier artifact/test adapter, additional human labels, extraction/duplicate/factuality audits, review-time study and final presentation. Do not tune using final-test labels.
