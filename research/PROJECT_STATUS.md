# September 2026 research milestones

For subsequent evaluations, see the [weekly study and tiebreaker results](README.md#weekly-comparison).

## September 27 · Life and health insurance ranking

Updated September 27, 2026. David confirmed recently raised, pre-seed through
Series B companies in life and health insurance. The initial recency window is
configurable at 90 days, with global geographic scope (current news discovery is English-language and US-edition). Scope is confirmed; scoring anchors
still require independent calibration.

Implemented a separate focused thesis, stage/date gates, original-text and human-label
validation, company-group split guards, keyword and TF-IDF/logistic-regression
comparison, local embedding integration, provenance-checked LLM prediction import,
and shared held-out classification/ranking metrics. The website's live ranking has
not been replaced by an unvalidated model.

Expanded discovery from 199 to 2,488 distinct RSS URLs across 72 date-windowed
queries; all original records are retained. All 72 queries succeeded, though eight
may be capped. 898 headlines show a financing signal: 616 pass provisional stage/date
gates, 252 require stage review, and 30 are excluded. Broad controls are included;
these are not counts of relevant life/health companies.

Prepared 278 additional blinded source-screening candidates in six R1/R2 batches:
218 from insurance-related queries and 60 controls. Provisional deduplication and
known pilot exclusions leave a 22-candidate shortfall against the 300-review target.
The prior 48-record calibration pilot remains unchanged. Alias/round resolution,
source verification, permitted original text and human labels are still outstanding.
No real model metrics are reported. See `docs/life_health_study.md` for audit counts,
limitations and reproduction commands. The 45-test research suite passes.

The prior generalized thesis is preserved, with thesis/protocol snapshots in
`config/archive/`. Historical pilot outputs retain their original rubric. The
focused pilot is an additional calibration sample and is excluded from final test.

---

## September 25 · Company profile extension

Updated: September 25, 2026.

### Company profiles added

- Added three sourced website profiles: Sprinter Health, Vori Health and Epicore
  Biosystems, with nine founder bios and 21 named investor relationships.
- Linked all 16 disclosed organizations to official websites; distinguished five
  individual angels, prior-round investors, unknown current ownership and unknown
  current fundraising. Full cap tables remain unavailable in reviewed sources.
- Structured source records and pilot IDs support reproducible joins and data
  quality analysis. `scripts/audit_company_profiles.py` reports coverage and
  missing source publication dates. Human verification is pending.
- Profiles are current product enrichment, excluded from historical model inputs
  and blinded labeling packets to prevent temporal leakage. The other 45 pilot
  companies have not yet been researched for profile enrichment.
- These product additions do not change the research milestone: original texts,
  human labels and held-out model evaluation remain outstanding.

### SEC extension completed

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
- Original pilot labels, original-text status and model results are unchanged.
- GitHub synchronization uses the authorized signed-in browser and the repository's
  existing source-import workflow; website deployment is a separate step.

### Completed in this milestone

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

### What these data are, and are not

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

### Validation

- Python suite: 33 tests passed, including SEC normalization, joins, provenance,
  amendment chains, candidate boundaries and reproducibility checks.
- Original pilot rebuilds and SEC import require no network calls or API credentials.
  SEC bulk download is a separate explicit command; source ZIPs must be available
  for a full import. The checked-in selected-field extract supports offline review.
- Browser visual/interaction verification is incomplete: the cloud browser
  prohibits navigation to local-file URLs. Do not claim browser QA passed.
- The website now includes the initial company profiles described above.
- Source changes are versioned in Git. GitHub synchronization does not publish
  website changes or confirm the candidate entity/round matches.

### Decisions and human work needed

1. David approves or edits the generalized thesis; it is not frozen.
2. Identify an independent second reviewer (not a second AI run).
3. Independently review the 48 company-rounds, resolve rubric ambiguity, then freeze
   the rubric and retain adjudication history.
4. Choose permitted sources and establish original-text retention for the full corpus.
5. Freeze the full sampling frame and company-level train/validation/test manifest.
   Exclude pilot company groups from the final test.

### Next research milestone

Collect permitted original announcement texts and scale toward 500–1,000
announcements with approximately 300 reviewed company-rounds. Complete the source
and field audits, then compare keywords, TF-IDF/logistic regression, embeddings and
LLM-assisted approaches on the same held-out human-labeled set. Metrics must include
both K=10 and K=20, macro F1, factuality, runtime, cost and review-time tradeoffs.

Do not skip this evidence-building phase in favor of website features.


### Operational public funding feed

The website now has a D1-backed feed separate from research datasets and evaluation.
It collects a rolling four-day SEC Form D daily-index window in resumable batches,
PR Newswire and GlobeNewswire RSS, targeted funding-publication RSS and a Google
News funding query. Source URLs, dates,
collection timestamps and failures are retained. SEC amendments, pooled funds and
debt-only offerings are excluded from new-company results. Matching remains keyword
and rule based; it is not a validated NLP model. SEC industry labels rarely support
detailed capability matching. No complete historical or global coverage is claimed.
Human labeling, independent review and held-out ranking evaluation remain outstanding.
