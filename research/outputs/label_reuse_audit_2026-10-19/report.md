# Which earlier reviews can we reuse?

October 19, 2026. Audit only; no ratings changed and no models trained.

**24 identity groups are ready under the current rubric. 108 additional groups are conditional candidates, not training-ready labels.**

The audit reconciled 147 development/calibration review rows into 132 conservative identity groups. U4 repeats prior companies; the partial D7 submission and structured D7 dataset are versions of the same 24 companies, not extra samples.

| Collection | Rows | Reuse decision |
|---|---:|---|
| R1/R2 combined development | 100 | Prior development data; current-rubric review and evidence checks required |
| U4 use-case calibration | 15 | Re-ratings of prior companies; do not count as 15 new examples |
| D6 feedback | 8 | Reconcile mixed applicability/strategic-interest semantics |
| D7 complete review | 24 | Current-rubric development labels already used |
| F1 test | 50 | Reserve; do not train |
| U5 test | 50 | Reserve; do not train |
| H8 test | 30 | Reserve; do not train |

The 198-entry historical boundary registry records prior exposure for sample selection. It is not 198 additional labels, nor a blanket prohibition on reusing established development companies. Completed test identities are checked separately. Any detected test overlap overrides reuse eligibility.

## What this means for sample size

Starting from 24 ready groups, reaching 100 would require 76 additional usable current-rubric labels; reaching 150 would require 126. There are 108 conditional existing groups that could reduce new-company sourcing, but each still needs reconciliation and usable evidence. These are planning counts, not guaranteed usable additions. Do not assume all will be relevant, adequately described or independently identifiable.

## Gaps to fill before requesting more reviews

1. Core insurance and benefits: all five current High labels are from targeted discovery. Add independently sourced SEC/news examples with verified customers and concrete insurance/benefits workflows; retain authentic Low labels in the same categories.

2. Transferable corporate workflows: improve coverage of recruiting, engineering/data, financial analysis and operations. Record the supported workflow without inventing a Unum use case or automatically calling generic automation relevant.

3. Difficult negatives: include AI/automation serving military or industrial hardware, hospitals, consumer products, lending and commercial-only niches. They should share vocabulary with positives; do not use blanket exclusion rules where a genuine relevant workflow exists.

4. Customer evidence: only 9 of 24 D7 descriptions explicitly name a customer segment, and economic buyers remain unadjudicated. Capture product, customer segment and workflow from company sources with URLs and access dates before labeling.

5. Label consistency: retain applicability separately from funding eligibility, buying priority, geography and existing internal alternatives. Unknown remains unknown. Do not infer new ratings from reviewer notes or retrospectively rewrite old scores.

## Recommended next action

Prepare a small, balanced reuse packet from the conditional queue, prioritizing D6/U4 companies with existing sourced descriptions and specific coverage gaps. Recheck evidence before asking for current-rubric confirmation. Preserve prior ratings privately for audit, but hide them in the review form to reduce anchoring. Do not send the entire queue for review or collect 100 new companies immediately.

This audit itself requires no new review from you. The exact number of additional human judgments depends on which old companies survive identity/evidence checks and on how large a development set we choose. More labels are useful only if they improve coverage and consistency.

## Research boundary

The next model will be developed after seeing H8 errors. Preserve H8 as the first-model result; it cannot independently validate changes inspired by it. Keep F1/U5/H8 out of training and use a separate future test only if making a new improvement claim. All current findings remain exploratory and single-reviewer.
