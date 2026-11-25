# Unum sourcing scope, version 0.4

Status: scope defined; implementation pending. This document records the user's clarified interests. The examples and label rules below are an operational interpretation for the next development cycle, not claims about measured model performance.

## Three search lanes

| Lane | Example capabilities | What establishes fit |
| --- | --- | --- |
| Insurance back-office automation | Document processing, claims and underwriting operations, policy servicing, billing, reconciliation, compliance and internal service workflows | A supported insurance workflow or a directly applicable capability. Cross-line platforms can qualify even if they also serve property/casualty insurers. |
| Related InsurTech | Insurance administration, distribution, broker tools, insurance data, fraud tools and relevant new products | A concrete connection to Unum's life, health, group insurance or benefits activities; not simply the word “InsurTech.” |
| AI for employee benefits | Enrollment, administration, navigation, employee support, leave, disability and employer/broker workflows | Explicit AI capability with benefits functionality. A named insurer customer is not required. |

These lanes are alternatives: a company need not match all three. AI is not a requirement for every insurance automation or InsurTech company.

## Relevance and evidence

- **High:** Clear, source-supported fit to a core lane with a specific workflow or benefits function.
- **Medium:** Documented capability with a plausible, explicitly mapped application; insurance or benefits applicability still needs verification.
- **Low:** Enough information to establish no meaningful fit. Generic AI, hospital products and clinical care alone are insufficient.
- **Unknown:** Not enough evidence to judge. Enrich the description instead of automatically marking it Low.

Use company websites or LinkedIn for descriptions and preserve the source URL and retrieval date. Record the supported capability, lane, mapped workflow, missing information and reviewer's reason. Distinguish a potential use at Unum from a verified existing insurance customer or deployment. General enterprise automation can be Medium when a documented capability maps to a specific workflow; generic enterprise marketing alone does not suffice.

## Funding is a separate dimension

Retain the existing preference for recently funded companies (90 days), pre-seed through Series B. Do not lower a company's thematic relevance merely because its stage is unknown. Show unknown funding eligibility explicitly and keep newly discovered relevant companies in a separate discovery queue when funding is unverified. “First seen” does not prove “newly founded.” SEC securities amounts sold do not establish a round size, round stage or current open raise.

## Research boundary and next implementation

The completed 50-company evaluation, its labels, prompts, model files and configurations remain unchanged. This scope is a new development version, not a revised interpretation of that test's scores. The existing one-reviewer approach continues. Any later relabeling must retain the original labels and identify the rubric version.

Next, implement evidence-backed lane tagging and relevance scoring on development data. Review errors and data gaps there, then freeze the revised method before collecting a new evaluation sample. Report precision, recall, F1, ranking quality and evidence coverage with sample counts and uncertainty; do not claim that this written scope alone improves those metrics.

Machine-readable companion: `research/config/unum_use_cases_v0_4.json`. It is deliberately a scope specification, not a drop-in replacement for the old keyword model. No website deployment or model retraining is included in this change.
