# Four-way representation findings

Verified October 19, 2026. All four methods use the same 24 D7 companies and ten saved four-fold validation partitions. H8 is not included.

| Method | Precision | Recall | F1 | P@5 | NDCG@5 |
|---|---:|---:|---:|---:|---:|
| Original TF-IDF | 53.3% | 84.6% | 65.3% | 64.0% | 57.1% |
| Structured TF-IDF | 52.9% | 80.0% | 63.6% | 64.0% | 55.9% |
| Original MiniLM | 56.1% | 74.6% | 64.0% | 52.0% | 41.0% |
| Structured MiniLM | 58.4% | 73.1% | 64.8% | 50.0% | 44.4% |

Original TF-IDF has the highest mean F1 and shares the best P@5 with structured TF-IDF. Structured MiniLM has the highest precision but lower recall. Structuring text lowers TF-IDF F1 by about 1.7 percentage points, and raises MiniLM F1 by about 0.8 points. Neither comparison demonstrates a reliable independent improvement. No significance claim is made.

These are averages over reused development examples, not 240 independent companies. The structured representation was designed after inspecting H8 errors. Pooled ranking combines fold-specific models; within-fold top-three results remain in metrics.json. A 64% mean P@5 means an average of 3.2 relevant results among five across partitions, not a fixed production success rate.

Practical implication: retain original TF-IDF as the research reference; do not deploy a replacement based on these small differences. Structured evidence helps inspection and reveals missing customers, but does not by itself establish better predictive performance. Prioritize better sourced descriptions and broader, consistently labeled development examples if further modeling is needed.

Capstone implication: simple methods remain competitive; more sophisticated embeddings trade recall for precision here. Present these results separately from the frozen H8 test (F1 46.2% on 22 scorable companies). Their samples and evaluation designs differ, so their numbers should not be treated as a before/after improvement.

Verification: archive hashes and fixed inputs match; all 160 method/fold assignments match; all classification and pooled ranking metrics recomputed; 80 embedding fold classifiers independently refitted from the supplied vectors; original/structured TF-IDF matches the prior local run. The encoder weights are not present here, so embedding generation itself was not independently repeated. Original uploaded outputs are preserved without modification.
