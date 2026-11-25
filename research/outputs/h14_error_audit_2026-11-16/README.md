# H14 diagnosis: useful enterprise workflows missed by a sparse indicator

This is post-test diagnosis, not independent validation. Original H14 labels, inputs, predictions and metrics remain unchanged. No new evidence was gathered or substituted. The audit decomposes the saved linear model's logit margins, checks similarity to the 80 development descriptions and reports vocabulary gaps. Feature associations explain a fitted decision, not a company's real business relevance or a causal effect.

| Case | Website | Observed mechanism |
|---|---|---|
| Island | https://www.island.io/ | All six binary indicators are zero. Security, access and controls terms push the fitted score toward Low. Its nearest development description has cosine similarity only about 0.17. |
| enso | https://www.enso.bot/autonomous-marketing | All six indicators are zero. Sales and marketing use is already described, but the corporate-workflow flag lacks those concepts. Generic business/operations words push toward Low. Nearest similarity about 0.12. |
| Dodge AI | https://www.getdodge.ai/ | Software flag is on, corporate-workflow flag is off despite ERP/application-support text. Medium is narrowly below Low: probabilities 0.334 versus 0.355. Nearest similarity about 0.18. |
| HiringCafe | https://hiringcafe.com/ | Recruiting triggers the corporate-workflow flag without checking that the main audience is job seekers. It is the largest positive contribution to Medium-versus-Low (+0.3025) and High-versus-Low (+0.1868). |

HiringCafe's ranking first does not mean confident High classification: its probabilities are nearly tied (Low 0.3350, Medium 0.3314, High 0.3336). The ranking weights High probability by three; weakly differentiated classes therefore still create a numerical order. These probabilities are uncalibrated.

The stored descriptions already mention the core workflows of the missed companies, so these failures cannot be attributed solely to missing product evidence. Weak lexical neighbors suggest limited transferable representation/support, but this audit does not establish how much additional labeling or a semantic model would help. All H14 Inputs/Outputs fields contain unverified placeholders, which also produce learned token contributions; this known representation limitation is not edited after the test.

## One focused experiment

`next-experiment.json` fixed one replacement corporate-workflow indicator before evaluating it: require a business customer, exclude consumer/job-seeker-led descriptions, and recognize enterprise security, ERP/application support, marketing/sales and the existing workflow families. No company names or H14 ratings appear in the rule. The other five indicators, feature weight, descriptions, targets, classifier, folds and ranking remain unchanged. Because the hypothesis arose from H14 errors, it is explicitly development work.

The candidate was tested once on the same 80-company, 20-fold development design. See `../buyer_workflow80_2026-11-16/README.md`. It improves classification modestly but does not meet the fixed ranking/classification gate. Do not replace the model or claim that these H14 errors have been fixed; H14 was not rescored.
