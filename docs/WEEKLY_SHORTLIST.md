# How the weekly shortlist works

[Live shortlist](https://venture-sourcing-lab.dsdadio.chatgpt.site/) · [Funding search](https://venture-sourcing-lab.dsdadio.chatgpt.site/funding-search) · [Model comparison](https://venture-sourcing-lab.dsdadio.chatgpt.site/weekly-review) · [Project overview](../README.md)

## How I start a new week

I built this to keep a steady flow of newly funded companies in front of me. On Monday, I check the funding week and the date the list was scored. I look up earlier rounds to see whether I’m meeting a new company or revisiting one I already know. Then I read the first five names, work through the next five and compare them with TF-IDF.

A financing is a reason to look. Before passing a lead along, I verify the announcement, who buys the product and where it might help Unum or Colonial Life.

## The two Qwen views

I give Qwen3 1.7B the same buyer, product and workflow description twice. The first pass produces a fit score from 0 to 1. A score of 1.00 is the highest fit the model can assign. The second pass asks eight narrower questions, so companies with identical original scores can earn different totals out of 100.

| Website option | Sort first by | Break ties with |
| --- | --- | --- |
| [Original Qwen + 100-point tiebreaker](https://venture-sourcing-lab.dsdadio.chatgpt.site/) (default) | Original fit score | Higher point total |
| [100-point score](https://venture-sourcing-lab.dsdadio.chatgpt.site/?ranking=points) | Point total | Higher original fit score |

Each view ranks the full group before selecting up to ten companies. If both scores tie, the fixed input order decides. A company needs a valid primary score for that view. A missing secondary score follows a valid zero. TF-IDF runs independently, so it can still show a company that lacks a Qwen score.

In the December 12, 2026 batch of 52 companies, Formal ranked 14th by default, third with points first and fifth on TF-IDF. Its [work with Gusto](https://www.formal.ai/customers/gusto/) made me wonder how a benefits service team could protect sensitive information in a support ticket. I kept this live example separate from the two weeks I graded.

## How I assigned the points

| Area | Maximum | What I looked for |
| --- | ---: | --- |
| Insurance | 30 | An insurance use, with extra weight for life, health and group coverage |
| Back-office automation | 25 | A specific office task, especially an insurance workflow |
| Employee benefits | 20 | An employer or payroll use, with extra weight for a direct workplace benefit |
| Strategic fit | 15 | Relevance to Unum grounded in at least one of the three areas above |
| Evidence | 10 | Up to five for a specific buyer, product and task, plus five for a linked customer example |

I chose these weights. The model’s relative support for Yes and No gives partial credit. The [questions and weights](../walkthrough/weekly/qwen-prompt.json) and [scoring code](../walkthrough/weekly/qwen_points.py) show the calculation. I round each area to one decimal place before adding the five scores. The archived profiles had no separate customer links, so they could receive at most 95 points.

[See the comparison on the same 59 graded companies](../research/README.md#how-i-tested-the-tiebreaker)

## When the live site updates

The funding feed refreshes daily. On Sunday mornings Pacific time, the scheduled task checks eligible profiles for the Monday–Sunday UTC funding week. When the inputs change, it runs both Qwen passes and publishes the two rankings together. The previous completed list and its scoring date stay visible while a new run is pending. Routine updates require no manual uploads.

I keep the date I found a financing separate from the date the company announced it. A company needs a source for its buyer, product and workflow and a verified announcement in the funding week. I check unknown stages separately. Earlier rounds remain searchable.

## Why the local app looks different

The web app in this repository preserves my November TF-IDF implementation. The [Python walkthrough](../walkthrough/README.md#compare-both-qwen-rankings) lets you try the two Qwen ranking orders on your own examples. The hosted site uses a completed batch and handles its own schedule. Running the walkthrough has no effect on the website.

The remaining sections describe the original TF-IDF app.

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
