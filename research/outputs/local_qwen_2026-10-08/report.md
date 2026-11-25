# Local LLM development comparison

One reviewer; 95 known labels; five human unknown labels excluded. These are exploratory development scores, not final-test results.

| Method | Broad precision | Broad recall | Binary F1 | Three-class macro F1 | Accuracy |
|---|---:|---:|---:|---:|---:|
| inner_selected | 72.2% | 61.9% | 66.7% | 46.5% | 60.0% |
| semantic_embeddings | 61.4% | 64.3% | 62.8% | 41.7% | 50.5% |
| frozen_keywords | 85.7% | 14.3% | 24.5% | 29.2% | 56.8% |
| local_llm | 78.3% | 42.9% | 55.4% | 37.5% | 51.6% |

Local LLM coverage: 80/95 known-label companies. Model abstentions: 0; invalid outputs: 15. Abstentions count as errors for exact accuracy and as misses for class recall. Broad precision only counts explicit Medium/High recommendations.

| Actual / predicted | Low | Medium | High | Abstain / invalid |
|---|---:|---:|---:|---:|
| Low | 41 | 0 | 5 | 7 |
| Medium | 10 | 0 | 9 | 3 |
| High | 6 | 1 | 8 | 5 |

## Ranking on matched evaluation folds

All model abstentions sort last under the declared operational policy. Equal scores are tie-averaged. The JSON includes @20 and full-100 precision bounds for unknown human labels.

| Fold | Method | Precision@10 | Recall@10 | NDCG@10 |
|---|---|---:|---:|---:|
| 1 | frozen_keywords | 56.6% | 40.4% | 0.551 |
| 1 | inner_selected | 70.0% | 50.0% | 0.558 |
| 1 | semantic_embeddings | 70.0% | 50.0% | 0.619 |
| 1 | local_llm | 57.1% | 40.8% | 0.576 |
| 2 | frozen_keywords | 54.7% | 36.4% | 0.513 |
| 2 | inner_selected | 80.0% | 53.3% | 0.711 |
| 2 | semantic_embeddings | 60.0% | 40.0% | 0.551 |
| 2 | local_llm | 76.0% | 50.7% | 0.559 |
| 3 | frozen_keywords | 47.5% | 36.5% | 0.451 |
| 3 | inner_selected | 70.0% | 53.8% | 0.491 |
| 3 | semantic_embeddings | 90.0% | 69.2% | 0.728 |
| 3 | local_llm | 66.0% | 50.8% | 0.501 |

## Provenance and limits

Model: `qwen3:1.7b`; exact digest and runtime settings are recorded in metrics.json. Source and prompt hashes were checked against the frozen requests. Raw answers were checked against every normalized prediction. No API charges were incurred by this local inference workflow; electricity and hardware costs were not measured.

Baseline results are reused from the frozen local MiniLM run, on the same labels and folds. LLM predictions use a fixed prompt; no human labels entered its requests. These previously inspected labels still make the comparison development evidence.

- Previously inspected development labels; not an untouched test
- Single reviewer and enriched nonrandom sample
- LLM scores are self-reported relevance, not calibrated probabilities
- Quoted text validation checks provenance, not whether evidence entails the label
- Fixed-prompt LLM is not trained on these labels; encoding/classifier and LLM methods differ
- Source factuality and financing eligibility require separate audits
