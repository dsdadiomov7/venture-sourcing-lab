# Venture Sourcing Lab

**David Dadiomov** · Master of Data Science · Northeastern University

If I have time to review ten recently funded companies, which ten should I look at first for Unum? I used public funding announcements and SEC Form D filings to test how well different models identify companies worth a closer look. My focus was pre-seed through Series B companies working in life and health insurance, insurance operations and employee benefits.

**[Try the ranking models](walkthrough/README.md)** · **[Open the weekly top ten](https://venture-sourcing-lab.dsdadio.chatgpt.site/)** · **[Read the research guide](research/README.md)**

## What reached the first ten?

In the November 23–29 weekly test, workflow-aware TF-IDF surfaced **four relevant companies in ten**, compared with three each for keywords and MiniLM. Counting two borderline Medium grades as Low erased the lead. The hosted shortlist uses TF-IDF. The course submission includes its shared guest login.

In the October evaluation, MiniLM and the description-first classifier each surfaced **five relevant companies in ten slots**. Keyword rules averaged **1.46 in ten** because many companies shared a score. I reviewed 50 companies and could grade 48. Seven of those 48 received Medium or High, the two grades that counted as relevant.

**Share of the top ten rated Medium or High, October 11**

![October Precision@10 across seven methods. The description-first and MiniLM classifiers each reached 50%, original TF-IDF 40%, evidence-checked Qwen 25.2%, Qwen labels 21.3%, thesis similarity 20% and keywords 14.6%.](docs/images/october-precision.png)

The practical question is what happens to a useful company when the model is uncertain. In a separate November test, the workflow model put **three of four relevant companies** in the first ten, but its classification cutoff would have kept only one. I would use the ranking to decide what to read first, then check who buys the product and what work it helps them do. [October evaluation](https://github.com/dsdadiomov7/venture-sourcing-lab/blob/d27e2ceaa81680a5cb448cba0bb03519a7e980be/research/outputs/final_review_results_2026-10-11/README.md) · [November evaluation](https://github.com/dsdadiomov7/venture-sourcing-lab/blob/d27e2ceaa81680a5cb448cba0bb03519a7e980be/research/outputs/h14_evaluation_2026-11-16/README.md)

## Try it with three companies

Start with the fictional examples. Open the inputs and results side by side, then use the walkthrough to run the same comparison with your own descriptions.

| Start here | What you can do |
| --- | --- |
| [Example companies](walkthrough/example-companies.csv) · [Scored results](walkthrough/example-results.csv) | Compare the buyers, products and workflows. See which companies rise to the top under keywords and TF-IDF. |
| [Model walkthrough](walkthrough/README.md) | Change “disability insurance” to “disability coverage” and see the keyword score fall from 14 to 9. Run MiniLM or Qwen on the same input. |
| [Weekly shortlist](docs/WEEKLY_SHORTLIST.md) | Workflow-aware TF-IDF automatically ranks companies with a sourced buyer, product and workflow. Each entry links to its financing and company website. |
| [Funding search](https://venture-sourcing-lab.dsdadio.chatgpt.site/funding-search) · [Collection notes](docs/FUNDING_FEED.md) | Search stored signals by theme, date and stage, then follow the source behind a financing. |

## Inside the repository

- [Research guide](research/README.md) — study results, review protocols and the original September pilot.
- [Company review protocol](research/docs/company_review_pilot.md) — how company identity, funding evidence and strategic fit were assessed.
- [Development guide](docs/DEVELOPMENT.md) — build commands, tests and a map of the application and research code.

The study uses public or synthetic records. I was the sole reviewer, so the results measure how closely the rankings matched my sourcing judgments.
