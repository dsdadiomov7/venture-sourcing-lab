# Fresh-company model evaluation — October 11, 2026

Verified 50 companies, 48 known labels (41 Low, 6 Medium, 1 High), two Unknown excluded. Relevant means Medium or High. Financing eligibility is separate.

| Method | Relevance precision | Relevance recall | Macro-F1 | Precision@10 | NDCG@10 | Label coverage |
| --- | --- | --- | --- | --- | --- | --- |
| Description-first classifier | 35.3% | 85.7% | 0.426 | 50.0% | 0.554 | 100.0% |
| Original TF-IDF classifier | 36.4% | 57.1% | 0.365 | 40.0% | 0.361 | 100.0% |
| MiniLM + trained classifier | 23.5% | 57.1% | 0.365 | 50.0% | 0.356 | 100.0% |
| Keyword rules | n/a | 0.0% | 0.307 | 14.6% | 0.151 | 100.0% |
| Local Qwen: labels only | 25.0% | 28.6% | 0.288 | 21.3% | 0.218 | 100.0% |
| Local Qwen: evidence checked | 40.0% | 28.6% | 0.256 | 25.2% | 0.332 | 77.1% |
| Direct thesis similarity | n/a | n/a | n/a | 20.0% | 0.136 | n/a |

Description-first has the best observed macro-F1 and NDCG@10, tied with MiniLM at 5/10 relevant top-ranked companies. It flags 17 companies: six relevant and eleven irrelevant. It misses XBP Global; Ema is ranked eighth but classified Medium instead of the reviewer’s High. No classifier predicts the sole High case correctly.

Its paired bootstrap macro-F1 difference versus keywords has a descriptive 95% interval [-0.010, 0.229], including zero. Do not claim a reliable overall winner. Keyword accuracy is 85.4% because every prediction is Low; relevance recall is zero. Tied keyword/Qwen rankings are averaged. Direct similarity has no classification threshold.

Qwen: 50 parseable raw labels. Twelve evidence failures: six over-length quotes, three whitespace-only mismatches, three unsupported insurance claims. 38/50 pass the full evidence check; among known labels 37/48 pass. Full denominators are retained.

Limits: one reviewer; only one High; equal-source broad-pool sampling; sparse descriptions; missing collector coverage; reviewer/model evidence asymmetry; a frozen insurance-specific rubric that may be narrower than the reviewer’s enterprise-use interests. The documented Ollama 0.40.2 amendment occurred after human review. These labels cannot be used for tuning while this is described as untouched test performance.

Verification recomputed saved classifier arithmetic, raw-answer parsing, metrics and bootstrap intervals without new inference. The only numerical differences are NDCG rounding at at most 1.2e-16. Original packet, labels and runtime bundle match the committed versions. Raw embedding generation and Qwen inference were not independently repeated.

See report.html for the figure, top ten and development priorities; metrics.json for complete numeric results; verification.json for provenance; llm-evidence-audit.json for rejection details.

The original uploaded ZIP is preserved losslessly in original-results.part1.b64 through part3.b64. Concatenate them, base64-decode and verify SHA-256 34178b74faf6e0ca35b751df2a9e6c9ae0507c2473dcacda1bfc5cd51787895e before using. The original upload also remains Library file libfile_e8f981b9e64081918aa7e2e2bbbfebd5.
