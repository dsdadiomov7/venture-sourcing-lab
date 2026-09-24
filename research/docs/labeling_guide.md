# Relevance Labeling Guide v0.1

## Unit of analysis

Label the company at the time of the financing round, using only evidence available in the retained public announcement and linked public sources. Multiple articles about the same round receive one company-round label.

## Generalized thesis dimensions

Review five dimensions:

1. **Sector fit:** employee benefits, workforce health, insurance technology or operations, benefits administration, financial wellness, or adjacent enterprise AI.
2. **Strategic relevance:** credible application to an insurer, benefits provider, employer, broker, or workforce ecosystem.
3. **Technology relevance:** differentiated software, data, automation, AI, or technology-enabled service.
4. **Target customer fit:** primarily B2B or B2B2C, with a plausible enterprise buyer.
5. **Stage fit:** generally pre-seed through Series C; later stages may remain relevant but should be noted.

## Labels

### High

The company clearly satisfies sector and strategic relevance, has a plausible target customer, and presents enough evidence to justify active review. A high label should be understandable without relying on confidential context.

### Medium

The company has a credible adjacency or incomplete fit. One or more dimensions are promising, but the use case, buyer, stage, or strategic connection is uncertain.

### Low

The company is outside the thesis, lacks a plausible strategic use case, or matches only generic terms without substantive relevance.

## Required annotation fields

Each label should include:

- `relevance_label`: high, medium, or low;
- `label_rationale`: one or two evidence-based sentences;
- `evidence_quote_or_field`: short source-supported evidence or field reference;
- `labeler_id`: pseudonymous reviewer identifier;
- `label_timestamp`: UTC timestamp;
- `uncertainty_flag`: yes or no;
- `adjudication_status`: not-needed, pending, or resolved.

## Ambiguity rules

- Do not infer a product, customer, or strategic application from a company name alone.
- Promotional use of “AI” is not sufficient for relevance.
- If two labels are equally plausible, select the lower label and set the uncertainty flag.
- If the announcement lacks enough product information, use medium only when other evidence supports an adjacency; otherwise use low.
- Record factual uncertainty separately from thesis uncertainty.

## Reviewer agreement

Invite a second reviewer to label at least 15–20% of the manually reviewed sample, stratified across preliminary labels. Report raw agreement and Cohen's kappa. Resolve disagreements through documented adjudication, while retaining both original labels.

## Leakage control

All articles and records for the same company or financing round must remain in the same train, validation, or test partition. Prefer time-based evaluation when sample size permits.
