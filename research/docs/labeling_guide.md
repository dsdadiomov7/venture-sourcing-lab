# Relevance Labeling Guide v0.2 (draft)

Status: proposed, not approved or frozen. Calibrate with two independent people,
document changes, then freeze before main annotation. This supersedes the earlier
15–20% double-labeling suggestion to match the latest proposal.

## Unit of analysis

Label the company at the financing round using that announcement and earlier linked
public evidence. Multiple articles about the same round receive one company-round
label. This 50-announcement pilot has 48 company-round review items, with earlier
related sources linked. Ignore later product claims in navigation or subsequent news.

## Generalized thesis (awaiting David's approval)

Software, data or technology-enabled services supporting insurers, benefits providers,
employers, brokers or the workforce ecosystem. Focus areas: employee benefits,
workforce health, insurance operations, benefits administration, financial wellness
and adjacent enterprise AI. Preferred stages: pre-seed through Series C.
Geography is a display filter in this pilot, not a relevance score.

## Proposed dimension anchors

| Dimension | 0 | 1 | 2 |
| --- | --- | --- | --- |
| Sector | Clearly outside focus areas | Adjacent market | Direct fit with stated focus areas |
| Strategic | No supported use case | Plausible indirect use | Explicit insurer, employer, benefits-provider or broker use case |
| Technology | No evidenced technology-enabled offering | Enabling technology, limited detail | Clearly described software, data or technology-enabled service |
| Customer | No relevant enterprise buyer | Indirect or mixed enterprise route | Explicit relevant enterprise or B2B2C buyer |
| Stage | Clearly outside range | Unspecified growth or uncertain boundary | Pre-seed through Series C, including an extension |

Unknown is not zero. If evidence cannot support a required score, select
`insufficient_evidence`, leave the final label unset and explain the gap. Generic
AI marketing is not sufficient evidence of differentiated technology.

## Proposed overall labels

- High: strategic score 2, all other dimensions at least 1, total at least 7.
- Low: sector and strategic scores both 0.
- Medium: evidence supports all five scores, but neither high nor low applies.
- Insufficient evidence is a review status, not a fourth relevance class.

### Synthetic anchors (not ground truth)

- Benefits software explicitly sold to employers, a described product and Series A:
  scores 2/2/2/2/2, high.
- Carbon-removal equipment with no supported insurer, benefits or workforce use
  case: sector 0 and strategic 0, low, regardless of the word AI.
- Enterprise software with plausible but unproven benefits use: potentially medium,
  depending on all five evidence-backed scores.
- A name and amount with no product details: insufficient evidence, not low.

## Annotation and audit fields

Retain dataset ID and SHA-256, rubric version, pseudonymous reviewer ID, record ID,
source URL, publication date, five scores, label, short source evidence and passage
location, rationale, source-verification checkbox, uncertainty flag, correction
notes and timezone-aware timestamp. Do not infer products or buyers from a name.
Treat issuer performance claims as claims, not independently verified findings.

Keep each reviewer's unmodified export. Store adjudicator, date, final label,
rationale and evidence separately. Never overwrite original judgments or metadata.
Do not use confidential employer criteria or data.

## Independent reviewers and agreement

1. Two different people independently label the entire 30–50-record pilot. Current
   packets cover 48 company-rounds. Reconcile anchors, then freeze the rubric.
2. Main study: independently double-label the entire held-out test set and at least
   25% of the training/validation sample.
3. Report percent agreement and linearly weighted Cohen's kappa before adjudication,
   with confusion matrix and coverage denominator. No complete pairs means no
   measured agreement. Constant-label undefined kappa is null, not zero.
4. Resolve disagreements, uncertainty and corrections in an adjudication log.
5. Reviewers must not see predictions, assistant summaries, provisional sector tags
   or each other's labels. Original announcements and company names remain visible.

R1 and R2 are blank packet identifiers, not two actual reviewers. David must identify
an independent second person. AI-generated labels are not independent human truth.

## Leakage control

Keep every article and financing round for a company in the same partition. Prefer
earlier training and later testing when coverage permits. The convenience pilot is
for development and rubric calibration: exclude all its company groups from final
held-out testing. Freeze the split manifest before model comparison.

## Using the local review files

Open `outputs/pilot/reviewer_R1.html` or `reviewer_R2.html` in a browser. Read original
sources, enter scores and evidence, and download JSON progress before closing.
There is no server upload or automatic persistence. Restore only your own export.
Send the two exports separately to the study coordinator.

From `research/`, after both exports are available:

```bash
PYTHONPATH=src python scripts/compare_reviewers.py /path/to/R1-review.json /path/to/R2-review.json --output outputs/reviews/agreement-001.json
```

The command refuses to overwrite an existing output. Pilot reliability does not
substitute for final test-set reliability. Never train on unresolved labels.
