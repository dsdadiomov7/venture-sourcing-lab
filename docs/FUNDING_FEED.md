# Public funding collection

`GET /api/funding` reads persisted records and source health from D1. The browser
filters that returned dataset by theme, sector, stage and date. It never substitutes
the historical pilot when the database fails. Results stay hidden until Search.

`POST /api/funding/refresh` collects news; `?source=sec` processes a SEC batch.
The client runs news first, then up to six separate SEC requests to avoid one long
combined request. Refresh is restricted to the Site owner. Set `FUNDING_OWNER_EMAIL`
as a Sites runtime secret and `SEC_USER_AGENT` to an identifying application contact.
Interactive authentication uses the platform's trusted user headers. Scheduled
requests also pass the private Site token in `X-Funding-Refresh-Token`, validated
with a constant-time comparison against the `FUNDING_REFRESH_TOKEN` runtime secret.
The platform gate still applies. If the Site token rotates, update this runtime
secret and redeploy before resuming scheduled refreshes. There is an additional origin
check for browser requests. A ten-minute D1 lease prevents overlapping refreshes.

Sources:

- SEC daily Form D indexes for the preceding four calendar days, excluding weekends.
  Today's index is excluded because it is not settled until overnight. Holiday 404s
  are skipped. Each request processes up to 40 previously unseen accessions, fetching
  their primary XML documents at fewer than two requests per second. The refresh
  client can continue for up to six batches; pending counts are visible. This is a
  rolling window, not a comprehensive historical backfill.
- PR Newswire main RSS and GlobeNewswire financing RSS.
- FinSMEs, Tech Funding News and TechCrunch venture RSS.
- When GlobeNewswire, FinSMEs or Tech Funding News cannot be collected directly,
  a separate Google News query discovers that publisher's indexed funding headlines.
  These results retain Google URLs and a provenance note. The UI labels this limited
  indexed coverage and keeps the direct-feed error visible. A backup's success never
  sets the direct source's last-success timestamp. Paused direct feeds are not retried.
- A Google News RSS funding query spanning healthtech, insurtech, fintech, AI and
  workforce. Google results link to the aggregator; original publisher identity and
  extracted amounts still require verification.

`SEC_USER_AGENT` must identify the application and a real contact email; invalid or
example contacts fail before a request is sent. Production keeps this value secret.
The downloader follows at most three same-origin HTTPS redirects, uses edge-compatible
manual redirect handling and bounds time and response size. HTTP 403 pauses that
source until its configuration changes; 429 honors Retry-After with a minimum one-hour
cooldown. Other HTTP failures receive a 15-minute cooldown. There are no automatic
request retries or proxy/alternate-host workarounds. Each source has an independent
status: idle, running, complete, partial or failed, plus attempt and success timestamps.
A changed source configuration permits a fresh validation, not a repeated loop.

News snapshots retain 30 days of available entries. RSS windows vary and may miss
releases between collections. Zero matches is valid. No comprehensive provider
coverage is implied. Business descriptions use feed excerpts or publisher RSS article
content. SEC theme matching uses issuer-reported industry only. Stage/sector rules
require review. News amounts are numeric only when the title explicitly identifies
USD. SEC amount sold is cumulative and never treated as a round size or proof of
current fundraising.

Duplicate source URLs/accessions are idempotent. SEC amendments and excluded funds
stay in storage but are hidden from new-funding search. Results show the latest
record per news company name or SEC CIK; cross-source entity resolution is not
verified, so the UI counts signals, not unique companies. Search retrieves at most
1,500 newest eligible records and displays a coverage notice when truncated.

The existing 2025 pilot is seeded separately and is opt-in. Research evaluation,
human labels, founder/investor enrichment and thesis ranking are separate work.

## Filing-level recovery

`funding_ingestion_issues` retains failed SEC accessions with their source URL,
filing date, reason, last attempt and retry time. Parser/issuer validation failures
are held for human review. Transport errors get a cooldown. Neither case blocks
later filings, and successful retries clear their issue. HTTP 403/429 still stops
SEC collection for the whole source. Counts of held, deferred and unprocessed
filings remain visible; a review backlog is never labeled complete. To reprocess a
reviewed filing, correct the parser or source problem and remove only its issue row.

## Running a refresh

The owner can use **Refresh sources** on the website. For an authorized scheduled
run, read the exact Site with the Sites connector, then send its short-lived
`siwc_bypass_bearer_token` to `scripts/refresh-funding.mjs` via hidden stdin:
one JSON line with `token` and optional `action: "status"` for a read-only check.
The script only contacts this Site's fixed origin. Never put credentials in CLI
arguments, source files, logs or the automation prompt. Refreshes do not redeploy.

Check every source result: HTTP 200 can still contain partial source failures.
Successful checks with zero new records are expected on repeated runs. The previous
dataset remains available when a source fails. Daily scheduling is managed through
the connected ChatGPT task, not a GitHub Actions workflow or an embedded Worker cron.

## Verification

Run `node scripts/test-company-search.mjs`, `node scripts/test-funding-parser.mjs`, `node scripts/test-funding-http.mjs`
and `pnpm exec tsc --noEmit --incremental false`. Schema migrations live in `drizzle/`.
Deploy with Sites so database migrations and runtime bindings are applied together.

## Funding search and ranking

I keep the funding signal and the company separate. A filing and a news article can point to the same business. The [funding search](https://venture-sourcing-lab.dsdadio.chatgpt.site/funding-search) shows the underlying records, ordered by date or company name. A company needs more evidence before it can enter the weekly ranking.

The [hosted shortlist](https://venture-sourcing-lab.dsdadio.chatgpt.site/) shows the last completed Qwen batch alongside TF-IDF. It starts with the original Qwen score, breaks ties with the 100-point assessment and lets me reverse that order. I use the funding search to distinguish new companies from follow-on rounds. The web app in this repository preserves the earlier workflow TF-IDF implementation. Its `GET /api/shortlist` handler reads stored evidence and returns up to ten companies. The classifier uses unigrams, bigrams and six workflow indicators. I rank by P(Medium) + 3 × P(High) to give stronger fits more weight.

Run `node scripts/test-weekly-shortlist.mjs` to compare the original implementation with the 40 saved Python scores and check week boundaries, eligibility and duplicate handling. Opening the shortlist never triggers data collection.

[Weekly eligibility and operating schedule](WEEKLY_SHORTLIST.md) · [Study results](../README.md#what-i-found)
