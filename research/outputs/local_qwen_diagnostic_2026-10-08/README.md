# Qwen raw-answer audit and labels-only diagnostic

All 100 saved raw answers and request hashes were checked. The original evaluation was reproduced to numeric tolerance 1e-12. No inference was rerun.

This is a post-hoc development diagnostic. The original evidence-checked evaluation is preserved unchanged. One reviewer supplied 95 known labels; five human unknowns remain excluded.

| Evaluation | Broad precision | Broad recall | Binary F1 | Three-class macro F1 | Exact accuracy |
|---|---:|---:|---:|---:|---:|
| Original evidence-checked | 78.3% | 42.9% | 55.4% | 37.5% | 51.6% |
| Labels only (diagnostic) | 80.0% | 57.1% | 66.7% | 44.2% | 63.2% |

Broad relevance combines Medium and High. Before quote rejection, Qwen identified 24 of 42 relevant companies among 30 recommendations. Its broad F1 equals the TF-IDF selection procedure (66.7%), with higher precision and lower recall. Three-class macro F1 remains lower (44.2% versus 46.5%). No Medium label was correctly classified.

## Evidence failures

| Failure category | Count |
|---|---:|
| changed quote and over word limit | 3 |
| exact quote over word limit | 8 |
| changed quote within word limit | 2 |
| investment criteria instead of source | 3 |

There are 16 failures across all 100 companies, including one human-unknown company; 15 affect the 95-row primary evaluation. Eleven of those 15 raw labels match the exact human class, but four do not. Quote failures must not be assumed to mean either correct or incorrect classification.

## Ranking

Labels-only mean Precision@10 is 81.0% and mean graded NDCG@10 is 0.658 across the same three separate evaluation pools. Original evidence-checked values are 66.4% and 0.545. TF-IDF values are 73.3% and 0.586; MiniLM values are 73.3% and 0.633. These are tie-averaged development comparisons, not a single top-30 list or evidence of statistical superiority.

## Reproduce

From the repository root:

```bash
python research/scripts/audit_local_llm.py --output research/outputs/local-llm-audit-recheck
```

Original records are stored losslessly as UTF-8 text plus per-file SHA-256 in raw-records.json. The audit reconstructs them in a temporary directory and calls the original evaluator. No model weights, credentials, or local environment directories are included.

Next: follow research/docs/final_test_protocol_2026-10-08.md. No final-test companies have been selected, labeled or scored by this audit.
