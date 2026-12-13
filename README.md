# Venture Sourcing Lab

**David Dadiomov** · Master of Data Science · Northeastern University

If I have time to review ten recently funded companies for Unum this week, which ten should I start with?

Recoop Disaster Insurance is a good example of why I built this. Its [SEC filing](https://www.sec.gov/Archives/edgar/data/1940874/000194087426000001/primary_doc.xml) told me how much the issuer had sold. The [product description](https://www.recoopinsurance.com/) gave me the detail I cared about. Employers can offer the policy as a workplace benefit. That gave me a reason to take a closer look.

I focused on companies from pre-seed through Series B working in life and health insurance, insurance operations and employee benefits. I wanted to see whether a model could find promising uses that a keyword search would miss.

**[Try the models](walkthrough/README.md)** · **[See the study results](#what-i-found)** · **[Open the live shortlist](https://venture-sourcing-lab.dsdadio.chatgpt.site/)** · **[Compare companies](https://venture-sourcing-lab.dsdadio.chatgpt.site/weekly-review)**

The examples here are public. The live site uses the guest login included in the course submission.

## What I found

I compared the first ten companies each method picked for two funding weeks in 2026. I counted a company as relevant if I rated it Medium or High for Unum or Colonial Life.

| Ranking method | Nov 23–29 | Nov 30–Dec 6 | Both weeks |
| --- | ---: | ---: | ---: |
| **Qwen, raw score** | **4 of 10** | **5 of 10** | **9 of 20 (45%)** |
| MiniLM classifier | 3 of 10 | 5 of 10 | 8 of 20 (40%) |
| Workflow TF-IDF | 4 of 10 | 3 of 10 | 7 of 20 (35%) |
| Keyword rules | 3 of 10 | 4 of 10 | 7 of 20 (35%) |
| Qwen, quote checked | 3 of 10 | 4 of 10 | 7 of 20 (35%) |

I saved the keyword, TF-IDF and MiniLM rankings before I graded the companies. I added Qwen later using the same 40 November profiles and 58 December profiles. For the last row, I took the same Qwen responses and moved those that failed the evidence checks to the bottom.

**Why I chose Qwen.** Qwen and MiniLM picked nine of the same companies. I’d explore seven of them. Qwen found two other leads I’d look at, while MiniLM found one. That gave Qwen a small lead across the two weeks. If I had read only five names a week, both would have found six relevant companies in ten.

For now, I use Qwen to decide where to start. I still check the buyer, the product and the financing before sharing a lead. I was the only reviewer, and I knew the original results when I added Qwen. I’d compare all four methods on a fresh week with a second reviewer before drawing a broader conclusion.

[How I graded the companies and checked the results](research/README.md#weekly-comparison) · [How the live shortlist works](docs/WEEKLY_SHORTLIST.md)

## Try it with three companies

Open the [fictional companies](walkthrough/example-companies.csv) and [scored results](walkthrough/example-results.csv) side by side. Example Benefits comes first under both keyword rules and workflow TF-IDF. Change “disability insurance” to “disability coverage” and its keyword score drops from 14 to 9. I’d still want to look at the company.

The [walkthrough](walkthrough/README.md) shows how to reproduce the example, add MiniLM and Qwen, or use your own descriptions.

## What runs where?

| Where to start | What you’ll find |
| --- | --- |
| [Live shortlist](https://venture-sourcing-lab.dsdadio.chatgpt.site/) | The most recent completed Qwen ranking, the scoring date and links to the evidence. The funding feed refreshes daily. On Sunday mornings Pacific time, Qwen runs if the eligible company profiles have changed. |
| [Funding search](https://venture-sourcing-lab.dsdadio.chatgpt.site/funding-search) | The wider set of stored signals. Search by theme or filter by date, stage and other criteria. Results sort by date or name. |
| [Web app in this repository](app/) | The earlier TF-IDF implementation. Running it locally shows how I built the original ranking. The hosted site uses a later Qwen workflow. |
| [Research guide](research/README.md) | The study designs, earlier experiments and September pilot. The course submission includes the saved weekly inputs, responses and final grades. |

## Why I focused on ranking

In October, I could grade 48 of 50 companies. Only seven were relevant. The keyword rules labeled every company Low, giving them 85.4% accuracy while missing all seven. For my work, the more useful question was how many good leads I’d find in the first ten.

The description-first classifier and MiniLM each put five relevant companies in those ten places. The chart averages over ties in the October test. The weekly comparison above uses the actual order I would see.

![October Precision@10 across seven methods. The description-first and MiniLM classifiers each reached 50%, original TF-IDF 40%, evidence-checked Qwen 25.2%, Qwen labels 21.3%, thesis similarity 20% and keywords 14.6%.](docs/images/october-precision.png)

In a separate test of 21 operating companies, the workflow model ranked three of the four relevant companies in the first ten. Filtering on its predicted grade would have kept only one. That’s why I use the score to order my reading.

[October evaluation](https://github.com/dsdadiomov7/venture-sourcing-lab/blob/d27e2ceaa81680a5cb448cba0bb03519a7e980be/research/outputs/final_review_results_2026-10-11/README.md) · [November evaluation](https://github.com/dsdadiomov7/venture-sourcing-lab/blob/d27e2ceaa81680a5cb448cba0bb03519a7e980be/research/outputs/h14_evaluation_2026-11-16/README.md)

[Company review protocol](research/docs/company_review_pilot.md) · [Funding sources](docs/FUNDING_FEED.md) · [Development guide](docs/DEVELOPMENT.md)
