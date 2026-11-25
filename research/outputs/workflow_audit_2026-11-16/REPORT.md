# Workflow and review-criteria audit — November 16, 2026

User clarification: both capability fit and Unum strategic priority matter. Retain both fields and show both in future decisions; this does not authorize averaging them, silently changing old labels, or inserting private reviewer judgments into public product descriptions.

Reviewed the saved 80-company development descriptions, all first-run out-of-fold predictions, D13 submitted answers, D11 submitted answers and the original complete D7 Pathwork answer. This is an analysis of frozen evidence, not fresh verification of current company offerings. No labels, descriptions, models or historical test results were changed.

## Recurring errors in the previous quarter-weight refinement

Each prediction below occurred in all five out-of-fold repetitions. These are repeated splits of the same companies, not five independent tests.

| Company | Human rating | Model prediction | Evidence and diagnosis |
|---|---|---|---|
| Tractable | Low | High | Saved description concerns vehicle-image damage appraisal. Reviewer explicitly excludes P&C. Claims/insurance vocabulary is insufficient to distinguish this from relevant insurance workflows. |
| Anterior | Low | High | Saved description concerns health-plan prior authorization, case management and payment integrity. Reviewer sees it as healthcare-focused. A health-plan buyer is not automatically the right Unum workflow. |
| Tennr | Medium | Low | Saved description covers provider intake, records and eligibility coordination. Reviewer proposes possible claims use. That transfer is a hypothesis, not a verified deployment; retain Medium and distinguish the evidence gap. |
| Vanta | Medium | Low | Saved description covers compliance evidence and vendor-risk processes. Reviewer proposes procurement use. Broad security categorization misses a specific possible internal workflow. |
| Ramp | Low | Medium | Saved description covers corporate spending and finance administration. Reviewer doubts its usefulness for finance. Broad corporate applicability is not enough to establish strategic priority. |
| Pathwork | Low | High | Saved description covers life/health underwriting and distribution. Original note says it would only help if it could support proof with claims. Its industry fits, but the intended claims-evidence use is not established in the description. |
| FinQuery | Medium | Low | Accounting workflow; reviewer suggests possible finance use. This differs from Ramp’s rating but is not inherently contradictory: products and perceived needs differ. |
| Rossum | High | Medium | Saved description is invoice processing; reviewer suggests claims. It is retrieved as relevant, but undergraded. Transfer to claims is not established by this frozen description. |
| Glean | High | Medium | Enterprise knowledge search; reviewer identifies internal knowledge use. This is a grading error, not a complete miss of relevance. |

## What the evidence supports

1. Sector flags alone are too coarse. P&C, provider care, health plans and life/disability/benefits need distinct workflow context. Do not create blanket exclusions for all healthcare or all companies outside insurance: Tennr and Vanta demonstrate why that would discard plausible transfers.
2. Some labels encode a potential use not established in the company description. The model cannot reliably infer organizational interest from generic product text. Public capability evidence and analyst use-case hypotheses must be separate, with a stated confidence/evidence status.
3. Some recurring errors are High-versus-Medium grading errors, not missed relevant companies. Report classification and retrieval errors separately.
4. The original Pathwork note provides a coherent reason for Low despite life/health terminology. Do not relabel it High merely to agree with model vocabulary.
5. D13's two fields agree on 12/12 examples, but that does not establish that capability and priority are the same target generally. Earlier mixed judgments remain unchanged; a single universal weighting of the two targets has not been chosen or validated.

## Proposed next model input design

Use a small structured record alongside the sourced description: actual customer, insurance line or business function, task performed, documented inputs/outputs, and whether the proposed Unum use is direct or transferable. Mark transfer evidence as verified, plausible but unverified, or insufficient. Derive public fields from cited sources without seeing the rating. Keep reviewer notes and desired labels out of company features.

For strategic priority, use a separately supplied, versioned Unum use-case brief that applies to every company in the batch. Do not train a priority model on private needs it never receives as input, and do not encode one-off company exceptions as rules. Present capability fit and priority separately before choosing an aggregation policy.

Before another training experiment, audit the underlying sources for the few specific transfer gaps (Tennr claims, Vanta procurement, Rossum claims, Pathwork claims evidence). Any refreshed descriptions should form a new development version with provenance, never overwrite frozen test inputs. No further broad labeling round is needed at this stage. H12 stays an inspected historical test and cannot be presented as fresh validation again.

## Scope

This audit does not prove a label is wrong, prove the hypothesized Unum uses work, or demonstrate a performance improvement. It identifies concrete gaps to resolve before further training. Existing first-run development metrics and the unsuccessful H12 test remain preserved.
