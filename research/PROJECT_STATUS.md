# Project Status — SEC Source-Linkage Pilot v0.3

Updated: September 24, 2026.

## SEC extension completed

- Downloaded all four official 2025 Form D quarterly bulk archives.
- Joined 56,519 submission rows to issuer/offering data; excluded pooled funds
  from candidate generation, without calling every other issuer a startup.
- Retained 24 distinct candidate filings across 12 of 48 pilot companies, with
  source hashes, selected raw business fields, URLs, amendment links and timing flags.
- Six companies have exact normalized-name candidates. All entity and round
  matches remain unconfirmed; broad candidates visibly include false positives.
- Added provisional amount comparisons with currency, security, basis, name and
  timing gates. No announcement values are overwritten and no amendments summed.
- Added explicit cached downloads with fair-access throttling, plus offline import.
- `data/sec/README.md` documents reproduction, review requirements and limitations.
- Original pilot labels, original-text status, model results and website are unchanged.
- GitHub synchronization uses the authorized signed-in browser and the repository's
  existing source-import workflow; website deployment is a separate step.

## Completed in this milestone

- Individually opened 50 issuer announcements published in 2025.
- Preserved source URLs, publication dates, collection date, factual metadata,
  funding interpretation and explicitly flagged assistant-written paraphrases.
- Identified 48 company/round families; retained earlier Epicore and Nest updates.
- Built reproducible metadata EDA, source/sector/stage/date diagnostics and a
  disclosed-amount distribution with explicit exclusions and denominators.
- Created separate R1/R2 browser review packets for 48 company-rounds, randomized
  reproducibly and blinded to summaries, sector tags and model predictions.
- Added validation and pre-adjudication percent agreement, linear weighted Cohen's
  kappa, confusion matrix and an unresolved-review/adjudication queue.
- Updated the protocol to require two reviewers for the full pilot and test set
  and at least 25% of train/validation.
- Added tests for provenance, packet completeness, blinding, round updates,
  missing/noncomparable amounts and honest absence of model/label metrics.

## What these data are, and are not

This is a search-selected convenience sample for schema testing and rubric
calibration. It is not the final research corpus, a market census or independent
verification of issuer claims. Metadata still needs human checking. No original
full text has been retained, and source-specific automated-access/retention
permission has not been established. Full-text records: 0. Human labels: 0.
Model evaluation results: none. The synthetic v0.1 tests remain separate.

Currency codes based on release context remain provisional. Publication dates
are not funding-close dates. Headlines may combine rounds, mix debt and equity or
describe cumulative totals. The report preserves these limitations. No ROI,
company-quality or investment-return conclusions follow from the pilot.

## Validation

- Python suite: 33 tests passed, including SEC normalization, joins, provenance,
  amendment chains, candidate boundaries and reproducibility checks.
- Original pilot rebuilds and SEC import require no network calls or API credentials.
  SEC bulk download is a separate explicit command; source ZIPs must be available
  for a full import. The checked-in selected-field extract supports offline review.
- Browser visual/interaction verification is incomplete: the cloud browser
  prohibits navigation to local-file URLs. Do not claim browser QA passed.
- The website and its production deployment are unchanged.
- Source changes are versioned in Git. GitHub synchronization does not publish
  website changes or confirm the candidate entity/round matches.

## Decisions and human work needed

1. David approves or edits the generalized thesis; it is not frozen.
2. Identify an independent second reviewer (not a second AI run).
3. Independently review the 48 company-rounds, resolve rubric ambiguity, then freeze
   the rubric and retain adjudication history.
4. Choose permitted sources and establish original-text retention for the full corpus.
5. Freeze the full sampling frame and company-level train/validation/test manifest.
   Exclude pilot company groups from the final test.

## Next research milestone

Collect permitted original announcement texts and scale toward 500–1,000
announcements with approximately 300 reviewed company-rounds. Complete the source
and field audits, then compare keywords, TF-IDF/logistic regression, embeddings and
LLM-assisted approaches on the same held-out human-labeled set. Metrics must include
both K=10 and K=20, macro F1, factuality, runtime, cost and review-time tradeoffs.

Do not skip this evidence-building phase in favor of website features.
