# Venture Sourcing Lab

**David Dadiomov** · Master of Data Science · Northeastern University

From September through December 2026, I built and tested the Venture Sourcing Lab to help Unum decide which newly funded startups to meet each week. I wanted to find products that could help us process claims, administer benefits or support brokers.

I completed **547 manual reviews** covering an estimated **508 companies and issuers**, including investment funds. The [semester review count](research/README.md#semester-review-count) accounts for 39 repeat reviews. The final ranking comparison used 59 of those reviews to evaluate four methods on a pool of 98 companies.

I look for companies from pre-seed through Series B in life and health insurance, employee benefits and back-office automation. Funding news and SEC filings tell me where to start. I group repeat coverage of a round, then look for evidence of who buys the product and what they use it for.

Take Recoop Disaster Insurance. Its [SEC filing](https://www.sec.gov/Archives/edgar/data/1940874/000194087426000001/primary_doc.xml) gave me a legal name and an amount sold. Its [product page](https://www.recoopinsurance.com/) told me employers could offer the policy as a workplace benefit. That gave me a question for our brokers. Are employers asking for disaster coverage alongside the benefits they offer today?

**If I can review ten companies a week, can I find more leads worth exploring than I would with a keyword search?**

**[Try the models](walkthrough/README.md)** · **[See the study results](#what-i-found)** · **[Open the live shortlist](https://venture-sourcing-lab.dsdadio.chatgpt.site/)** · **[Compare companies](https://venture-sourcing-lab.dsdadio.chatgpt.site/weekly-review)**

The examples here are public. The live site uses the guest login included in the course submission.

## What I found

I started with a pilot in September. In October, my keyword rules missed all seven companies I considered relevant. In November, I tested whether describing who buys a product and how they use it would improve the rankings.

For the final comparison, all four methods ranked the same 98 companies from two funding weeks in 2026. There were 40 companies from November 23–29 and 58 from November 30–December 6. I compared each method’s top ten picks per week and also checked how Qwen performed when I required a supporting quote. I graded 59 profiles with the rankings hidden and counted High or Medium ratings for Unum or Colonial Life as relevant.

| Ranking method | Nov 23–29 | Nov 30–Dec 6 | Both weeks |
| --- | ---: | ---: | ---: |
| **Qwen, raw score** | **4 of 10** | **5 of 10** | **9 of 20 (45%)** |
| MiniLM classifier | 3 of 10 | 5 of 10 | 8 of 20 (40%) |
| Workflow TF-IDF | 4 of 10 | 3 of 10 | 7 of 20 (35%) |
| Keyword rules | 3 of 10 | 4 of 10 | 7 of 20 (35%) |
| Qwen, quote checked | 3 of 10 | 4 of 10 | 7 of 20 (35%) |

I saved the keyword, TF-IDF and MiniLM rankings before I graded the companies. I added Qwen later using the same 40 November profiles and 58 December profiles. For the last row, I took the same Qwen responses and moved those that failed the evidence checks to the bottom.

**Why I chose Qwen.** Qwen and MiniLM picked nine of the same companies. I’d explore seven of them. Qwen found two other leads I’d look at, while MiniLM found one. That gave Qwen a small lead across the two weeks. If I had read only five names a week, both would have found six relevant companies in ten.

## Why I use the 100-point tiebreaker

All ten companies on Qwen’s November shortlist scored 1.00. I asked Qwen eight more questions about each profile. With the resulting points as a tiebreaker, Playbook moved from seventh to third. Its software turns approved procedures into instructions for AI agents. I’d ask how it handles a step that needs a person’s approval.

When I took the **first five companies each week**, the tiebreaker gave me 7 relevant leads in 10 spots, up from 6. At ten per week, both orders found 9 of 20 among the 59 companies I graded. The gain came entirely from November. I chose this rule after seeing the results and would test it again with a second reviewer.

The [live shortlist](https://venture-sourcing-lab.dsdadio.chatgpt.site/) opens on **Original Qwen + 100-point tiebreaker** with TF-IDF alongside it. The [100-point score](https://venture-sourcing-lab.dsdadio.chatgpt.site/?ranking=points) option puts the points first and uses original Qwen to break ties. Both views rank the whole eligible group before showing ten companies.

[How I graded the companies](research/README.md#weekly-comparison) · [What changed at five and ten](research/README.md#how-i-tested-the-tiebreaker) · [How the live shortlist works](docs/WEEKLY_SHORTLIST.md)

## Try it with three companies

Open the [fictional companies](walkthrough/example-companies.csv) and [scored results](walkthrough/example-results.csv) side by side. Example Benefits comes first under both keyword rules and workflow TF-IDF. Change “disability insurance” to “disability coverage” and its keyword score drops from 14 to 9. I’d still want to look at the company.

The [walkthrough](walkthrough/README.md) shows how to reproduce the example, add MiniLM, [run both Qwen rankings](walkthrough/README.md#compare-both-qwen-rankings) or use your own company descriptions.

## What runs where?

| Where to start | What you’ll find |
| --- | --- |
| [Live shortlist](https://venture-sourcing-lab.dsdadio.chatgpt.site/) | Both Qwen rankings, TF-IDF, the scoring date and links to the evidence. The funding feed refreshes daily. On Sunday mornings Pacific time, Qwen runs if the eligible profiles have changed. |
| [Funding search](https://venture-sourcing-lab.dsdadio.chatgpt.site/funding-search) | The wider set of stored signals. Search by theme or filter by date, stage and other criteria. Results sort by date or name. |
| [Web app in this repository](app/) | The original TF-IDF app from November. The Python walkthrough runs the two Qwen passes locally. The hosted site handles the weekly schedule. |
| [Research guide](research/README.md) | The study designs, earlier experiments and September pilot. The course submission includes the saved weekly inputs, responses and final grades. |

## Why I focused on ranking

In October, I could grade 48 of 50 companies. Only seven were relevant. The keyword rules labeled every company Low, giving them 85.4% accuracy while missing all seven. For my work, the more useful question was how many good leads I’d find in the first ten.

The description-first classifier and MiniLM each put five relevant companies in those ten places. The chart averages over ties in the October test. The weekly comparison above uses the actual order I would see.

![October Precision@10 across seven methods. The description-first and MiniLM classifiers each reached 50%, original TF-IDF 40%, evidence-checked Qwen 25.2%, Qwen labels 21.3%, thesis similarity 20% and keywords 14.6%.](docs/images/october-precision.png)

In a separate test of 21 operating companies, the workflow model ranked three of the four relevant companies in the first ten. Filtering on its predicted grade would have kept only one. That’s why I use the score to order my reading.

[October evaluation](https://github.com/dsdadiomov7/venture-sourcing-lab/blob/d27e2ceaa81680a5cb448cba0bb03519a7e980be/research/outputs/final_review_results_2026-10-11/README.md) · [November evaluation](https://github.com/dsdadiomov7/venture-sourcing-lab/blob/d27e2ceaa81680a5cb448cba0bb03519a7e980be/research/outputs/h14_evaluation_2026-11-16/README.md)

[Company review protocol](research/docs/company_review_pilot.md) · [Funding sources](docs/FUNDING_FEED.md) · [Development guide](docs/DEVELOPMENT.md)
