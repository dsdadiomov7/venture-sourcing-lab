# Running the weekly shortlist

The home page ranks evidence-ready companies from the current Monday–Sunday UTC
funding week. The link to funding search covers the wider signal pool. The same
trained model runs for every viewer, without a grading or model-selection step.
Eligible signals have a source URL and no known post-Series B stage. Unspecified
stage remains visible for verification. A company needs a verified website and
a sourced description of its customer, product and workflow to enter the list.
Different disclosures may point to one company. The coverage counts distinguish
source signals from evidence-ready companies. Funding dates are disclosure dates.
The November study supplies a clearly dated example if the feed is unavailable
or no current-week companies have sufficient evidence.

## Unattended refresh

Use the linked Site (Venture Sourcing Lab) to obtain its current service access.
The existing owner-authorized writer accepts the platform access credential for
this Site and its configured matching refresh credential. Follow the request
headers and batch handling in `scripts/refresh-funding.mjs`. Pass credentials
through hidden stdin, never source files, logs or chat. Stop and report access
errors if the configured credential no longer matches.

1. Refresh funding news and then SEC batches with the existing script. Respect
   paused sources and report coverage gaps. Read back `GET /api/funding`.
2. Use current-week stored public signals. Prioritize evidence gathering where
   a headline names an insurance or benefits buyer or a plausible shared
   workflow, then work through the remaining signals. Include documented
   low-fit sectors when evidence exists. Verify issuer identity against the
   funding source and official product website. Record the buyer, product and
   workflow in neutral language, with direct links. Leave unresolved records
   in Search. Do not invent URLs, ask for grades, or change model weights.
3. POST a JSON array to `/api/shortlist` using the same two authorization
   headers as the refresh script and Content-Type application/json. Each item
   contains `source` (exact stored financing URL), `name` (verified operating
   company), `website`, `evidenceUrl`, `customer`, `product`, and `workflow`.
   Submit up to 100 at once. Batches merge on the funding URL and are safe to
   repeat. On HTTP 409, retry the batch. Use the same canonical name and
   website for related disclosures. Omit unrelated links and unsupported claims.
4. Read back `GET /api/shortlist` and verify its week, counts, descending model
   scores and evidence links. Record the remaining evidence gaps. The Site
   recomputes ranks when read; routine refreshes need no deployment.
