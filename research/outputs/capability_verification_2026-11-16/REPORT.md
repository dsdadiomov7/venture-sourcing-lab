# Four-company capability verification — November 16, 2026

Primary-source research following the workflow audit. These findings are a separate development evidence supplement. Original ratings, training inputs, historical tests and predictions remain unchanged. Vendor documentation verifies that a feature is described publicly, not that it will work for Unum. Research was targeted after seeing labels and errors; this is adaptive development, not independent evaluation.

| Company | Documented task | Evidence status for proposed use | Remaining gap |
|---|---|---|---|
| Vanta | Vendor intake, assessment and procurement-status tracking before approval | Direct product documentation supports procurement risk review | Unum requirements, integrations and value versus existing tools unverified |
| Rossum | Medical-invoice extraction, validation and ERP posting at an accident-claims coordinator | Named vendor-published customer case supports claims-adjacent document work | Does not establish life/disability claims adjudication or medical-evidence interpretation |
| Tennr | Provider referrals, records retrieval, eligibility checks, prior authorization and documentation follow-up | Documented provider workflow; transfer to insurer claims remains a hypothesis | No reviewed source establishes a life/disability insurer claims deployment |
| Pathwork | Medical-record/APS review and source-linked summaries for life/health underwriting and distribution | Documented medical-evidence capability; claims transfer remains a hypothesis | Use of medical claims history for underwriting does not establish claims processing or benefit determination |

## Sources and bounded findings

### Vanta
https://help.vanta.com/en/articles/13688317-managing-vendor-procurement
https://help.vanta.com/en/articles/11345557-third-party-risk-management-product-overview

Help documentation describes employee intake forms, procurement integrations and assessments before vendor approval. This directly supports the reviewer's proposed procurement connection, specifically the risk-review portion of procurement. It does not establish full purchasing, negotiation or payment functionality. Feature availability can depend on plan/add-on. Preserve the user's Medium rating.

### Rossum
https://rossum.ai/customer-stories/trust/
https://rossum.ai/solutions/insurance/

The named Trust case describes a Portuguese healthcare coordinator serving accident insurers. The implemented process is medical-invoice handling: extraction, validation against master data and posting to an ERP. This is stronger evidence than a generic invoice-only description, but its scope is not autonomous claim adjudication. Case outcomes are vendor-reported. Preserve High; do not turn that rating into a product-performance claim.

### Tennr
https://www.tennr.com/solutions/health-systems
https://www.tennr.com/product

Public product information supports provider-side document and eligibility workflows, including retrieving missing records from connected systems and contacting referring providers. These capabilities could be relevant to claims intake by analogy, but the reviewed sources do not demonstrate the proposed Unum deployment. This is a plausible transfer requiring validation, not absence of all useful capability. Preserve Medium.

### Pathwork
https://www.pathwork.com/ai-life-insurance-underwriting
https://www.pathwork.com/resources/medical-data-launch

The company describes APS review, medical-record summarization, medical claims history, quotes and case placement for underwriting/distribution. Reading claims-history data is different from processing an insurance claim. A claims-evidence pilot could test transferability, but no such deployment was established in the reviewed material. Preserve Low and the original condition about usefulness for claims proof.

## Next implementation decision

Prepare a new development evidence version only after applying the same sourcing rules to comparable records, so four known error cases are not selectively embellished to match desired labels. Represent actual customer, performed task, documented input/output, and evidence level separately from proposed Unum use. Keep analyst hypotheses out of factual product text. Use the user's capability and priority judgments as distinct targets; do not merge them or invent replacement ratings. No retraining or promotion is justified from these four checks alone.
