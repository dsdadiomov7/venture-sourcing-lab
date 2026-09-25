# Company profiles

`company_profiles.json` powers `/companies` and `/companies/[slug]` directly.
It is a curated public-source enrichment pilot, checked September 25, 2026:
three companies, nine founder biographies, and 21 named investor relationships
(16 organizations with official website links and five named angels).

Each founder and investor has source IDs linked to a source register with URLs,
publication dates where established, and checked dates. Investor relationships
record a disclosed round and involvement; current holdings are unconfirmed and
ownership percentages are null. These are partial historical investor lists, not
verified cap tables. Named investors in all reviewed releases are included;
unnamed investors are acknowledged in coverage notes. Customers, partners and
SEC related persons are not silently converted into investors.

Company-owned current team pages take precedence for current roles. Historical
biographies supply background only. Jeffrey Model's current role is unconfirmed;
Ryan Grant is shown as an advisor based on Vori's current team page, rather than
repeating his former CEO title. No profile asserts current fundraising activity.

## Research use

The exact pilot record IDs support company-level joins, including both Epicore
round announcements. The other 45 pilot companies are **not yet researched** for
profiles, not companies with no founders or no investors. Collection is manual
and assistant-authored; human verification is pending. No automated enrichment
service, continuous refresh, ranking integration or cap-table upload is implied.

These 2026 observations are excluded from 2025 model inputs and blinded reviewer
packets (`modelInputEligible: false`). Do not use later investor or founder facts
to predict earlier labels. A future experiment needs source snapshots available
at its decision cutoff, a defined missing-data policy, and a held-out comparison
against the same baseline. Investor prestige is not a human relevance label.

Run the source/relationship audit with:

```bash
python scripts/audit_company_profiles.py
```

This reports coverage, source-date missingness and relationship counts. It is
data-quality EDA, not extraction accuracy or model performance. Verify new
profiles against public sources before extending coverage; preserve explicit
unknowns rather than guessing ownership or fundraising status.
