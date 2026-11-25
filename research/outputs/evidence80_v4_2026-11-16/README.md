# Source-verified description corrections — November 16, 2026

Checked seven regression-audit examples against their linked company websites. Corrected six descriptions and retained FurtherAI's existing wording. All 80 records remain in the research dataset; 74 model texts are byte-identical to v3. This was a targeted review after inspecting development errors, not a blinded review or a full refresh of all 80 companies.

| Company | Correction | Primary source |
|---|---|---|
| Axle | Explicit lender, dealership, rental and employer customer groups; vehicle and property coverage scope | https://www.axle.insure/ |
| Consint.AI | Distinguish health/general insurance claims products from hospital patient-journey and banking applications; life insurance is listed as a served industry | https://consint.ai/ |
| Model ML | Restore diligence, acquisition screening and investment-committee preparation workflows | https://modelml.com/product/workflows |
| Vic.ai | Include approval routing, exceptions and VicPay payment functionality | https://www.vic.ai/frequently-asked-questions |
| Fisent Technologies | Preserve wider financial-services scope and reimbursement-policy processing detail | https://fisent.com/use-cases-insurance/ |
| Metaview | Restore application review, interview notes and human hiring decisions | https://www.metaview.ai/about |
| FurtherAI | Checked and retained: life/health workflow scope already supported; no synonym change to satisfy regex | https://www.furtherai.com/lob/life-health |

Vendor descriptions establish advertised capabilities, not independently validated performance or deployment at Unum. Model ML customer wording is a summary of the financial advisory use cases on its workflow page. No claim of exclusivity is made for any company's market. Funding eligibility and SEC issuer-to-website identity were not reverified.

## Files
- source-review.json: review scope, source links, page-section locators and field support.
- changes.json: exact before/after fields and reasons.
- evidence.json: full versioned evidence register, with original provenance and field-level revisions.
- model-inputs.json: six factual fields only; no ratings, reviewer notes, change rationales or source metadata in model text.
- validation.json: input hashes, modified IDs and reference to unchanged v3 targets.
- research/scripts/export_evidence80_v4.py: reproducible exporter with first-result overwrite protection.

The source review was completed on November 16, 2026; that date is not a source publication date. Unchanged fields retain their prior evidence and dates. The parent evidence register and all earlier experiment outputs are preserved.

## Status and next evaluation
No retraining, label changes or website deployment occurred. Use the existing targets-revised.json, including Akur8 Medium. Better factual completeness is the purpose of this revision; accuracy improvements are not assumed.

If evaluating this revision next, keep the existing full-text quarter-indicator model, hyperparameters and folds fixed, and compare v3 versus v4 descriptions. Report all results regardless of direction. Do not combine this evidence revision with another model change. Such a comparison remains development analysis because these cases were selected after error inspection; it cannot replace a new frozen prospective test.

