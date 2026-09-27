# Public funding collection

`GET /api/funding` reads persisted records and source health from D1. The browser
filters that returned dataset by theme, sector, stage and date. It never substitutes
the historical pilot when the database fails. Results stay hidden until Search.

`POST /api/funding/refresh` is restricted to the Site owner. Set `FUNDING_OWNER_EMAIL`
as a Sites runtime secret and `SEC_USER_AGENT` to an identifying application contact.
Interactive authentication uses the platform's trusted user headers. Scheduled
requests also pass the private Site token in `X-Funding-Refresh-Token`, validated
with a constant-time comparison against the `FUNDING_REFRESH_TOKEN` runtime secret.
The platform gate still applies. If the Site token rotates, update this runtime
secret and redeploy before resuming scheduled refreshes. There is an additional origin
check for browser requests. A ten-minute D1 lease prevents overlapping refreshes.

Sources:

- SEC latest Form D Atom feed, bounded to 100 entries. Documents are retrieved at
  fewer than two requests per second. HTTP 403/429 and timeouts stop SEC collection;
  they are reported in the UI, without retries or alternate-host workarounds.
- PR Newswire main RSS snapshot, conservatively filtered to funding candidates.
- GlobeNewswire financing RSS snapshot, with the same candidate rules.

These feeds have limited windows. A daily collection can miss releases between
snapshots. Zero matches is valid. No comprehensive provider coverage or historical
backfill is implied. News descriptions come from RSS excerpts; SEC theme matching
uses issuer-reported industry only. Stage/sector rules require review. Amounts from
news are numeric only when the title explicitly identifies USD. SEC amount sold is
cumulative and is never treated as a round size or proof of current fundraising.

Duplicate source URLs/accessions are idempotent. SEC amendments and excluded funds
stay in storage but are hidden from new-funding search. Results show the latest
record per news company name or SEC CIK; cross-source entity resolution is not
verified, so the UI counts signals, not unique companies. Search retrieves at most
1,500 newest eligible records and displays a coverage notice when truncated.

The existing 2025 pilot is seeded separately and is opt-in. Research evaluation,
human labels, founder/investor enrichment and thesis ranking are separate work.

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

Run `node scripts/test-company-search.mjs`, `node scripts/test-funding-parser.mjs`
and `pnpm exec tsc --noEmit --incremental false`. Schema migrations live in `drizzle/`.
Deploy with Sites so database migrations and runtime bindings are applied together.
