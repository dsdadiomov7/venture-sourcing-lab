# How the weekly shortlist works

[Live shortlist](https://venture-sourcing-lab.dsdadio.chatgpt.site/) · [Funding search](https://venture-sourcing-lab.dsdadio.chatgpt.site/funding-search) · [Model comparison](https://venture-sourcing-lab.dsdadio.chatgpt.site/weekly-review) · [Project overview](../README.md)

## What I look at first

I start with the most recent completed list and check its funding week and scoring date. Qwen3 1.7B scores the buyer, product and workflow against my criteria for insurance and employee benefits. The raw score ranges from 0 to 1. The hosted site lists up to ten companies with the highest scores first.

A 1.00 is the highest score Qwen can assign. It tells me where to start reading. When scores tie, the site uses a fixed order. Before sharing a company, I open the funding source and check who uses the product, what it helps them do and when the issuer announced the round.

## When the live site updates

The funding feed refreshes daily. On Sunday mornings Pacific time, the scheduled task checks the eligible profiles for the Monday–Sunday UTC funding week. If the inputs have changed, it runs Qwen and publishes the completed results. The last completed list remains visible while the next one is pending. Routine updates require no manual upload.

I keep the date I found a financing separate from the date the company announced it. A company needs a source for its buyer, product and workflow and a verified announcement in the funding week. Earlier rounds and missing dates appear separately. A stage that remains unknown needs further checking.

## Why the local app looks different

The code here preserves the TF-IDF version I tested in November. That app recalculates a ranking when the list is read. The hosted website reads a saved Qwen batch. The [walkthrough](../walkthrough/README.md) lets you test both approaches with your own company descriptions.

The remaining sections describe the earlier TF-IDF implementation for maintainers. Its command-line checks and November example apply to the code in this repository.

## TF-IDF reference implementation

The home page ranks evidence-ready companies from the current Monday–Sunday UTC
funding week. The link to funding search covers the wider signal pool. The same
trained model runs for every viewer, without a grading or model-selection step.
Eligible signals have a source URL and no known post-Series B stage. Unspecified
stage remains visible for verification. A company needs a verified issuer announcement this week, a verified website and
a sourced description of its customer, product and workflow to enter the list.
Different disclosures may point to one company. The coverage counts distinguish
source signals from evidence-ready companies. Issuer dates and feed discovery dates are shown separately.
The November study supplies a clearly dated example if the feed is unavailable
or the feed has no signals for the week.

### Refreshing evidence for the reference implementation

For a separately configured test deployment, use that deployment’s authorized service access.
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

### Finding the announcement and customer

Use the first stored collection timestamp (UTC) for discovery. The feed story's
date is separate. For the issuer date, open the issuer's dated announcement or
its release syndicated by a wire or financing participant. Match the financing
by issuer, stage and amount. A news date, SEC filing date, first-sale date or
investor database timestamp alone cannot establish when the issuer announced it.

For a named round, send both announcementDate (YYYY-MM-DD) and announcementUrl
in the evidence record. Leave both absent if the issuer date remains unresolved.
Current-week verified announcements compete for the top ten. Earlier financings
discovered this week and records awaiting dates appear separately. The score uses
the existing buyer, product and workflow inputs. Discovery timing and customer
names carry no extra points. Legacy evidence remains available pending date checks.

For general-purpose AI, search the official site's customer stories, integrations
and case studies for named brokers, carriers, payroll platforms and benefits
administrators. Open a specific deployment. Describe who uses it and the task it
supports. Record customerName and customerStoryUrl together. Distinguish a plausible
transfer to group benefits from an established insurance deployment. A customer
logo or strategic investor alone does not establish a customer workflow.

Check prior rounds and issuer listing status. For a non-financing event, listed
issuer or documented post-Series B company, submit source, name, exclusion
(not-financing, listed-issuer or post-series-b), and exclusionUrl. Apply the same
check to repeat coverage of the same event. Keep ambiguous stages visible.

### Founder LinkedIn profiles

For each shortlisted company, check the issuer's team page, announcement or lead
investor's portfolio page for named founders. Match each person to a direct
LinkedIn profile using the name and company, or a link published by that source.
Include one entry per verified person in the optional `founders` array, with
`name`, `linkedinUrl` (a personal HTTPS /in/ URL) and `sourceUrl` (the page
confirming the founder role). Include the same verified profiles on repeat
coverage of the same issuer. Leave unverified profiles out. Founder information
appears under Evidence & dates and does not affect the model score.
