# Returned fresh-company review — October 11, 2026

All 50 rows were completed by the original single reviewer. Labels and company IDs were imported without correction, inferred replacements or model predictions. The submitted workbook remains unchanged.

| Relevance | SEC-containing | News-only | Total |
| --- | ---: | ---: | ---: |
| Low | 21 | 20 | 41 |
| Medium | 2 | 4 | 6 |
| High | 0 | 1 | 1 |
| Unknown | 2 | 0 | 2 |

Seven of 50 companies received Medium or High. This 14% is a descriptive yield for the deliberately source-balanced sample, **not model precision, Precision@50, a market prevalence estimate or a ranked-search result**. The sample was selected from the broad collected financing pool without relevance filtering, according to the saved protocol. The user's dissatisfaction is important evidence about the usefulness of that pool and the review workload.

The sole High company, Ema, was separately marked Later / public by the reviewer. Financing labels are preserved as annotations and have not been independently verified. A Form D does not establish round stage, and a filing's securities sold is not necessarily a venture round amount.

## Interpretation and safeguards

- The notes favor enterprise capabilities with plausible Unum/insurance uses and reject generic AI infrastructure, mining, real estate, dog food and general hospital/clinical products. Enterprise size alone should not become an automatic relevance rule. Preserve the original rubric and predictions for this evaluation; document any later rubric revision prospectively.
- A trivial all-Low rule would have 41/48 = 85.4% accuracy on known labels. That is an arithmetic reference, not an evaluated model result, and shows why accuracy alone would be misleading.
- Only one High label makes High-class recall extremely unstable. This batch cannot provide a precise estimate of strong-match retrieval or market-wide recall.
- No test predictions have been evaluated in this import. The frozen local-model run is still needed from the user's Mac. Do not train or tune on these labels and then report this batch as untouched test data.
- Keep this broad-source test. A future, separately defined evaluation of a thesis-focused candidate pipeline should measure ranked usefulness and include difficult negatives. Do not replace this sample with handpicked relevant companies or combine results without disclosing the sampling difference.

## Evidence differences

The workbook packet identity matches `44cc9ce9c89737bf11e5c0cdff8a99e05c3a6ee4e70a706ed41cc463cd30be5e`. All 50 IDs/names match the frozen packet.

The returned workbook contains three substantive edits outside the designated input columns: Astramir's industry cell was replaced with a funding note, 431 UNION ST MEMBERS LLC received a longer description, and Cruitical's funding link was replaced with a PitchBook link. These edits and additional URLs in reviewer notes are retained in `review-audit.json` as reviewer-supplied, unverified evidence. They are not copied into model features. Other recorded differences are whitespace or long-URL formula wrappers introduced on workbook save.

Some human judgments may therefore use more evidence than the model's original frozen text. Disclose that evidence asymmetry when reporting results; do not silently enrich the test features after seeing labels. The audit preserves the original and returned values and all reviewer notes. No review-time estimate was entered, and no time-saving claim is available.

## Provenance and next run

Submitted workbook Library ID: `libfile_7de7da4bbd008191af88ff400358a7ef`.

Workbook SHA-256: `552f07c32fe4934fd2d48f79a100b8b07dbe588f9015427d3b5940ad05a68267`.

Labels SHA-256: `337bbcfc5186f929352720870fd91d35af27865f80612520edc1e5e82a13959c`.

`research/scripts/import_fresh_review.py` implements the read-only workbook import. `labels.json` is compatible with the previously frozen `fresh_test.py evaluate` command. Its companion audit contains notes and funding judgments, which must not enter scoring. Preserve the first complete evaluation, report denominators and uncertainty, and make later improvements in a separately versioned development cycle.
