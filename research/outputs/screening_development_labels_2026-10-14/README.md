# D6 development feedback — October 14, 2026

All eight user ratings were received and frozen: **1 High, 4 Medium, 3 Low, 0 Unknown**. The source is the user’s numbered reply in the project conversation. IDs and company order match the GitHub-verified D6 packet. Spelling/case normalization changes no rating; notes are preserved verbatim.

| ID | Company | Rating |
|---|---|---|
| D6-001 | Tundr | High |
| D6-002 | Mezisa Systems | Medium |
| D6-003 | Baselayer | Medium |
| D6-004 | Palma.ai | Low |
| D6-005 | RiskScout | Low |
| D6-006 | Siftwell Analytics | Medium |
| D6-007 | Oliver Software | Low |
| D6-008 | Orca Advisor | Medium |

## Interpretation before training

These ratings were requested as public-capability relevance. Their reasons also include strategic interest and existing alternatives. Keep the submitted labels intact, but do not automatically feed them into an objective public-capability classifier as clean ground truth.

- Palma’s reason is limited interest in AI governance. That does not negate a source-supported governance capability.
- RiskScout’s “same as above” is ambiguous. Its recorded company description concerns banking compliance and fraud automation, not a claim that it is an AI-governance vendor. Preserve Low without guessing a different reason.
- Oliver’s reason is an existing internal solution. That is reviewer-specific prioritization context, not public evidence that the vendor lacks capabilities.
- Mezisa and Baselayer remain Medium as submitted despite product/applicability uncertainty; do not silently convert them to Unknown.
- Siftwell’s underwriting application and Orca’s Colonial Life application are reviewer hypotheses to investigate. They are not confirmed product functionality, customers or integrations.

No separate strategic-priority scores were supplied; none were fabricated. Analyst interpretation flags remain separate from the human label and verbatim notes. Company descriptions and the development packet are unchanged.

## Next development step

Use this feedback to clarify the target: source-supported capability versus reviewer-specific sourcing priority. Expand the independently sourced development set and collect consistent labels before fitting the next supervised model. Preserve uncertainty and possible applications as separate fields. If ratings are revisited, create a new label version and retain this original.

No training, threshold tuning, scoring or performance evaluation occurred during this import. The eight purposefully selected companies are development material only. They do not measure improvement, and cannot be reused as an untouched test. The completed F1 and U5 studies remain unchanged.
