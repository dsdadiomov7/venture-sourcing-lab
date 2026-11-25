# Unum scope calibration: returned review

The user completed all 15 company ratings and all 15 reasons on October 13, 2026. Counts: **5 High, 4 Medium, 6 Low, 0 Unknown**. Cell values and formulas outside the two review columns match the supplied workbook. Original ratings, source descriptions and the completed 50-company evaluation remain unchanged. Reasons are preserved verbatim in `labels.json`.

## Decisions supported by the review

| Rating | Companies |
| --- | --- |
| High | Consint.AI, Corridor, Outmarket AI, Panora, Kanu AI |
| Medium | Artificial Labs, NeuralKart, Sherpa, Chamelio |
| Low | Healia, Miter, Axle, Fisent Technologies, EliseAI, Penelope Health |

These are the reviewer's current strategic judgments, not investment recommendations or independently verified claims about the companies.

## Implications for the next ranking version

1. **Require a concrete Unum application.** A generic insurance, AI or healthcare label does not establish a strong fit. Commercial/P&C focus can limit applicability: Axle was Low, Artificial Labs Medium. NeuralKart's health capabilities warranted Medium rather than automatic High.
2. **Surface broker and benefits distribution opportunities.** Corridor, Outmarket and Panora were High. The reviewer suggested possible ICHRA, HR Connect and broker competitiveness use cases. These are exploration hypotheses, not verified integrations or partnerships.
3. **Keep general enterprise applications conditional.** Sherpa's possible Colonial Life/1099 workforce application and Chamelio's possible legal-team application were Medium. These examples do not imply all HR or legal software qualifies.
4. **Distinguish public capability fit from internal adoption considerations.** The reviewer rated Consint and Kanu High while requiring differentiation from existing tools. EliseAI was Low partly because of potentially overlapping internal capability. Healia was Low based on earlier internal diligence and concerns described by the reviewer. Do not turn those concerns into an external legal conclusion or infer them from public website text.
5. **Do not generalize a single rejection into a blanket rule.** Fisent remained Low despite insurance automation positioning; the reviewer would still check with the business. Penelope's payer/provider application and Miter's construction focus were not attractive. Preserve these exact judgments and record the scope limits rather than overriding them with keywords.

## Modeling boundary

The next prototype should expose public workflow evidence and a proposed Unum application separately from reviewer-entered organizational fit. Internal vendor overlap, business demand and past diligence stay unknown unless supplied by a reviewer. Record them as manual context, not as fabricated public features.

Preserve the submitted strategic-relevance label. Do not silently derive a second "public relevance" ground-truth label. Comparisons against these labels must disclose that some decisions use information unavailable to a public-description model. Any future multi-dimension labels require explicit collection rather than an analyst's reinterpretation of this review.

This is assisted, purposive calibration using previously reviewed development companies and refreshed descriptions. The prior and current ratings are not directly comparable as a clean performance experiment: scope, evidence and use-case prompts changed. No precision, recall or model improvement is established by the 5/4/6 distribution. New labeled examples must be separate from the completed test, and the revised method must be frozen before its next evaluation. Continue with one reviewer.

## Files and provenance

- `labels.json`: exact returned ratings and reasons, stable IDs, rubric version and source hashes.
- `review-audit.json`: completeness, comparison scope and limitations.
- Importer: `research/scripts/import_unum_calibration.py`.
- Returned source: `Unum_Use_Case_Review_15(1).xlsx` (retained original upload).
- Original packet: `research/outputs/unum_calibration_2026-10-13/review-packet.json`.

No model was trained or deployed during this import. No website or collector settings were changed.
