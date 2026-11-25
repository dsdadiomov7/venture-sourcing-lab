# R2 reviewer corrections

October 6, 2026. Seven cells changed across six companies: four source/reason cells, two stage labels, and one financing-evidence label. All 50 relevance labels, all recency labels, company descriptions and the Evidence/Guide sheets are unchanged.

The original held-out report remains intact. Recomputed classification and ranking metrics using the original saved predictions match exactly. No training, threshold changes or new model features were used. This is a post-result correction check, not a second independent experiment.

| Measure | Classifier | Keywords | Change |
|---|---:|---:|---|
| Precision, Medium/High | 48.3% | 100.0% | None |
| Recall, Medium/High | 87.5% | 25.0% | None |
| Binary F1 | 62.2% | 40.0% | None |
| Macro F1, three classes | 32.9% | 33.6% | None |
| Precision@10, known-label pool | 90.0% | 56.4% | None |

48 known labels and two unknowns; ranking averages keyword score ties. These estimates describe this small single-reviewer sample. The classifier finds more relevant cases but still produces false positives and confuses Medium with High.

| Company | Revision check |
|---|---|
| Miter | Miter company release dated September 30, 2026 supports Series B financing. Broken-link issue resolved. |
| Numerant, Inc. | Numeral link replaced by PitchBook profile. Page could not be retrieved. Numerant identity, stage and High-relevance rationale remain unverified. |
| mutex | Replacement article and company release support mutex Series A on September 30, 2026. Reze assists medical institutions with claims preparation/checking. This is assistant-sourced evidence, not a human-written rationale or proof of an insurer-side buyer. |
| Usawa Care | Series A changed to Seed, consistent with the linked article reporting a September 23, 2026 seed round. |
| Yerk, Inc. | Financing evidence changed from Unclear to Venture round. This removes the label inconsistency with recent financing Yes. The event and date have not been independently verified. |
| Acuitive Technologies | Automotive article replaced with Acuitive-named Fundz URL; stage changed from Unknown to Seed. Page could not be retrieved, so stage, event and date remain unverified. |

44 rows now contain only a URL in the reason field. Numerant and mutex still lack a reviewer-written relevance explanation. Links supplied by the reviewer are retained even when the page could not be retrieved. No relevance judgments were fabricated or silently corrected.

## Source checks

Retrieved October 6, 2026. Only Miter, mutex and Usawa were substantively checked; the remainder are not independently validated.
- Miter: https://www.prnewswire.com/news-releases/miter-the-ai-platform-for-construction-raises-40-million-for-the-built-world-302893778.html
- mutex: https://www.thesaasnews.com/news/mutex-co-ltd-raises-281-6m-series-a/
- mutex: https://prtimes.jp/main/html/rd/p/000000021.000133022.html
- Usawa Care: https://www.thesaasnews.com/news/usawa-raises-3m-seed/

## Next step

Clarify Numerant’s business and the reviewer’s High-relevance reason. Preserve original test results; resolve entity uncertainty before reusing that row for training. Continue model-development comparisons using a new untouched test set for any tuned model.

Reproduce: `python research/scripts/record_r2_revision.py`. This uses the saved revised labels and original predictions, and asserts exact metric equality. The original workbook remains unchanged.
