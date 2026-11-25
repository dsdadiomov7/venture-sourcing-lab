# Evidence80 v2 — November 16, 2026

Implemented a consistent separation of inherited public capability summaries, source provenance, human targets, reviewer notes and later research supplements across all 80 development records. This is a schema/provenance migration, not a newly verified dataset or a model-performance improvement.

## Files and rules

- evidence-register.json: actual customer, product, workflow and market parsed from the existing sourced summary. Each record has source URLs and available recorded source-check dates. All inherited summaries carry the same explicit status: not freshly reverified. Inputs, outputs, Unum deployments and transfer evidence remain unknown unless separately established; none are invented.
- model-inputs.json: only IDs, grouping IDs, the exact existing evidence description and its hash. Company names, analyst notes, targets, research-selection status and desired applications are excluded from training text. All 80 descriptions remain byte-identical to the prior development80 version.
- targets.json: original capability and strategic-priority ratings kept in distinct columns, with source files. All capability labels preserved. Of 80 records, 60 have submitted priority ratings; 20 D11 operating records lack this separate rating. No missing priority was copied from capability.
- analyst-notes.json: exact reviewer comments, explicitly disallowed as model input or automatic source evidence. A suggestion such as possible claims use is not a product fact.
- research-supplements.json: four November 16 primary-source checks, explicitly selected after examining errors and not injected into the model features. Direct feature documentation, a vendor-reported customer case and unverified transfer hypotheses are distinguished.

## Recovered distinctions

| Company | Capability | Priority |
|---|---|---|
| Bevaya / Roots Automation | Medium | High |
| Complaion | Low | Unknown |
| Ando | Low | Medium |
| Orca Advisor | Low | Medium |
| NeuralKart | Medium | Low |

The other 55 explicit pairs match. Unknown is not a contrary known label. These differences are preserved judgments, not automatically errors. They show why D13's 12 matching pairs should not be generalized to the full dataset.

## Readiness

Ready: reproducible separation; all 80 source links attached; 80 unchanged capability labels; recovered explicit priority labels; feature-export leakage checks; prior datasets and tests untouched.

Not ready for a claim of evidence-driven model improvement: only four companies received the latest targeted verification. Input/output facts and direct-versus-transfer evidence have not been systematically verified across all 80. Source links and inherited summaries do not alone establish current feature availability or a Unum deployment.

Retraining on this export would use the same texts and labels as the previous experiment. It would not test the proposed improvement. Accordingly no retraining, model promotion, deployment or fresh-test scoring occurred.

Before a new experiment, apply a predeclared source extraction template to the development set without giving the extractor the ratings or reviewer notes. Record actual customer, task, supported inputs/outputs, source date and evidence level. Keep a common, separately versioned Unum use-case brief for contextual relevance. Assess capability and priority separately; do not silently average them. Known-label priority subsets must exclude Unknown and missing targets, with coverage disclosed. Preserve all historical tests and require different companies for future independent testing.
