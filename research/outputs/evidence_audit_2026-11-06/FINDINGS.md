# Company evidence audit — November 6, 2026

Reviewed official websites for seven recurring ranking errors. This is a diagnostic audit, not a new training run or completed enrichment of all 48 companies. The current labels, dataset and website are unchanged.

## What we learned

Missing evidence is only part of the problem. Four records already contain their core customer/workflow distinctions (Prodoc, Miter, Sherpa and Siftwell). Heron's structured customer field can be completed; FurtherAI and Consint offer more specific insurance evidence than the current summaries capture. These findings do not establish that revised descriptions will improve performance.

| Company | Audit finding | Official sources |
|---|---|---|
| Prodoc AI | Customer and workflow already explicit; no material missing segment fact. | [Source 1](https://www.prodoc.ai/about) |
| Miter | Customer and workflow already explicit; preserve benefits capability rather than suppress it to fit the Low rating. | [Source 1](https://www.miter.com/) |
| Heron | Fill the structured customer field currently marked Unknown; retain commercial-insurance scope. | [Source 1](https://www.herondata.io/insurance/email-submission-clearance) |
| FurtherAI | Material specificity missing: the original general description does not contain the explicit life/health tasks. | [Source 1](https://www.furtherai.com/); [Source 2](https://www.furtherai.com/lob/life-health) |
| Sherpa | Core customer and tasks already present. Transfer to an insurer is an analyst hypothesis, not a vendor deployment claim. | [Source 1](https://sherpahq.ai/) |
| Consint.AI | Separate insurer claims products from hospital products; name health-insurer/TPA buyers explicitly. | [Source 1](https://consint.ai/) |
| Siftwell Analytics, Inc. | Customer distinction already present. Add operational specificity without recasting member analytics as proven underwriting. | [Source 1](https://siftwell.ai/); [Source 2](https://siftwell.ai/solutions/) |

The machine-readable audit contains short source-grounded candidate descriptions, unknowns, source sections and check dates. Its factual fields contain no reviewer labels or notes. Candidate descriptions are not yet training eligible. The original descriptions remain preserved, and their hashes are recorded.

## Interpretation

Broad automation language alone cannot distinguish the buyer or business task. However, several distinctions already existed in the old input, so simply making text longer is not a demonstrated fix. A small selected sample, how the model represents language, and differences between public capabilities and personal strategic judgments may all contribute. These are hypotheses, not measured causes. We will not fabricate relevance explanations or change a company's facts to match a label.

Sherpa's potential use inside an insurer would be an applicability inference; its reviewed page describes external-workforce operations. Siftwell's reviewed pages describe health-plan member management, not demonstrated life/disability underwriting. FurtherAI has an explicit life/health task page; a customer logo alone was not used as proof of deployment. All retained product statements are company claims, not independently verified performance results.

## Next execution gate

Apply checklist.json to the remaining 41 companies using the same source budget and fields. Review all seven candidates against that same checklist before release. Then build a separate versioned dataset, retaining the existing 48 labels, and compare descriptions under fixed model settings and identical folds. Do not retrain on selectively enriched error cases alone. This remains development work; fresh independent evaluation is still needed.

## Verification

48 unique review IDs in coverage; seven audited candidates all map to the original dataset; source URLs present; labels absent from factual candidates; original dataset hash unchanged. No model scores, funding claims, website deployment or label edits were produced by this audit.
