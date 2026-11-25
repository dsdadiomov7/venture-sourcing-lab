# Interpretation and next step

The frozen keyword baseline leads on classification F1 (76.2%) and mean within-fold NDCG@3 (76.3%). The original binary TF-IDF model reaches F1 70.0% and within-fold NDCG@3 65.1%.

The graded models classify every out-of-fold company as relevant at the fixed 0.5 combined High+Medium threshold, matching the always-review classification baseline (F1 73.7%). Their pooled top-five ranking is encouraging, but pooled predictions mix different fold models. The predeclared primary ranking metric does not establish a learned-model advantage. Do not promote a candidate based on the pooled top-five result.

The keyword rubric was informed by prior development labels. These are exploratory comparisons, not unbiased final-test performance. Batch-transfer results vary; descriptions and selection histories differ. More labeled examples and a separate untouched evaluation are needed before a deployment decision.

Next refinement should investigate false positives and high/medium distinctions using development data, with any threshold selection confined to inner training splits. Freeze the chosen approach before collecting a genuinely new evaluation set. Preserve F1/U5/H8 as historical results, not new independent tests. No claim of statistical significance or controlled improvement over the earlier 24-company run is supported.
