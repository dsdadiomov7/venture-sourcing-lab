# SEC Form D source-linkage pilot v0.3

This folder adds a second, structured source to the announcement pilot. It does
not overwrite announcement facts, human labels, reviewer packets or rankings.

## Source and scope

- Owner: U.S. Securities and Exchange Commission (issuer-reported filings).
- Catalog: https://www.sec.gov/data-research/sec-markets-data/form-d-data-sets
- Dictionary: https://www.sec.gov/files/Form_D.pdf
- Access guidance: https://www.sec.gov/about/developer-resources
- Access review and collection date: 2026-09-24.
- Four official quarterly ZIPs: 2025 Q1 through Q4, downloaded sequentially.
- Initial download identification: `VentureSourcingResearch/0.3` and project GitHub URL.
- `pilot_matches.json` records archive URLs, sizes, SHA-256 hashes and local file
  timestamps. A file timestamp is not the SEC publication or filing date.
- Bulk archives are published for public analysis. Respect SEC fair access rules;
  this is not blanket permission to crawl other sources or reuse their articles.
- Raw ZIPs are not committed: they contain unrelated people/address data. The
  committed extract retains only selected business/source fields for candidates.
  SEC issuer names and as-filed clarification fields are source data, not AI prose.

The date scope is **filing quarters**, not funding-close dates. Prenuvo's pilot
announcement concerns 2024 funding; it particularly needs earlier-quarter review.
Unmatched brands may use different legal names, may not file Form D, or may file
outside this window. Missing candidates must never be labeled "no funding."

## Reproduce

From `research/`, using Python 3.11+ and the standard library:

```bash
# Set SEC_USER_AGENT to your project name and real contact information first.
PYTHONPATH=src python scripts/fetch_sec_archives.py --year 2025
PYTHONPATH=src python scripts/build_sec_pilot.py \
  --archive 2025q1=data/sec/archives/2025q1_d.zip \
  --archive 2025q2=data/sec/archives/2025q2_d.zip \
  --archive 2025q3=data/sec/archives/2025q3_d.zip \
  --archive 2025q4=data/sec/archives/2025q4_d.zip
PYTHONPATH=src python -m unittest discover -s tests -v
```

Downloads are explicit, cached and sequential at no more than one per second;
they stop on HTTP errors, including 403/429. No identity rotation or bypass is
implemented. Downloads do not run from the website or during tests. Check newly
downloaded hashes against the manifest: SEC files may be revised. The downloaded
file timestamp can change while the source bytes remain identical.

## Method and review

Join `FORMDSUBMISSION`, `ISSUERS` and `OFFERING` on accession number, retaining
separate issuer sequence keys. Reject duplicate keys, missing columns, malformed
rows and unjoinable issuer rows. Retain D and D/A live records. Exclude declared
pooled funds from matching, but do not assume every remaining issuer is a startup.

Candidate generation uses legal-suffix normalization, exact current/previous
names, token-prefix matches and character similarity >=0.88. These are uncalibrated
rules, **not match probabilities**. No company is merged automatically. Broad
candidates intentionally expose false positives such as generic Origin/Rocket
names and AndHealth versus TadHealth. Six companies have exact normalized-name
candidates, not six confirmed funding events. Use `review.md` to examine links;
all 50 announcement records remain in the coverage denominator.

Before accepting a candidate, verify company domain/legal name, business,
location and relevant dates using primary sources; then separately verify whether
the announcement and filing describe the same round. Record reviewer, evidence,
decision and date in a future adjudication log. No such confirmations are claimed
in this milestone.

Explicit prior-accession references link amendments; absent predecessors are
flagged. Different offerings by the same CIK stay separate. No amendment amounts
are summed. Amount offered, sold and remaining stay distinct, including zero,
missing and indefinite values. Dollar values are decimal strings, not floats.
Only exact-name candidates within 180 filing-date days can receive provisional
arithmetic comparisons, and only when the currency/security/announcement basis
is eligible. Even then a difference is **not** a confirmed contradiction.

## Research role and limitations

This adds reproducible ingestion, entity-resolution candidates, source coverage,
missing-value handling and reconciliation diagnostics. It does not establish
classification/ranking performance. Human-labeled entity matches are needed to
measure linkage precision/recall. The next model experiment can compare
announcement-only and combined-source inputs on identical company-grouped
held-out splits. Never use filings published after a simulated decision time;
otherwise temporal leakage can create artificially good results.

Form D is not a complete venture census, has no reliable Series A/B field or
complete investor roster, and contains issuer-reported figures rather than SEC
verification. The checked-in extract is not a substitute for reading full filings.
Original announcement text and relevance labels remain outstanding.
