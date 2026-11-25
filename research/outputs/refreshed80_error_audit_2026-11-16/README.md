# Development error audit — November 16, 2026

The refreshed descriptions did not uniformly improve predictions. The clearest aggregate regression is the Medium class. This is a diagnostic of saved development predictions, not another training run.

## Existing indicator model: confusion counts
Rows are reviewer ratings; columns are model predictions. Each of 80 companies appears five times across repeated validation, so these are 400 predictions, not 400 independent companies.

| Reviewer rating | Old: Low | Old: Medium | Old: High | Refreshed: Low | Refreshed: Medium | Refreshed: High |
|---|---:|---:|---:|---:|---:|---:|
| Low | 84 | 30 | 26 | 86 | 31 | 23 |
| Medium | 40 | 53 | 27 | 40 | 40 | 40 |
| High | 7 | 22 | 111 | 3 | 26 | 111 |

Medium recall fell from 44.2% to 33.3%. High recall stayed 79.3%; Low recall rose from 60.0% to 61.4%. The Medium-to-High count rose by 13 in aggregate; this does not imply exactly 13 individual predictions moved directly from correct Medium to High.

## Concrete regressions
Correct predictions out of five repeats:

| Company | Reviewer rating | Old | Refreshed | Refreshed predictions |
|---|---|---:|---:|---|
| Fisent Technologies | Medium | 5 | 0 | High in all five |
| FurtherAI | High | 5 | 1 | Medium four times |
| Vic.ai | Medium | 4 | 0 | Low four times, High once |
| Consint.AI | High | 5 | 1 | Medium four times |
| Metaview | Medium | 4 | 0 | High three times, Low twice |
| Model ML | Medium | 3 | 0 | Low in all five |
| Axle | Low | 3 | 0 | Medium in all five |

These examples were chosen for regressions; they do not represent all outcomes. audit.json includes all 80 companies for both models, including improvements.

## What the text inspection suggests
This is a hypothesis, not an established causal explanation:
- Axle's old market explicitly specified vehicle/property insurance; the refreshed market says insurance verification. Its customer list also became less specific.
- Consint.AI's old description distinguished health-insurance operations from separate provider/banking products; the refreshed description compresses them.
- Model ML lost explicit diligence, acquisition-screening and investment-memo workflow details.
- FurtherAI's refreshed customer uses “Life and health insurance teams”; the existing regex insurance-buyer indicator does not match that phrase. The old “Insurers, MGAs and brokers” does match. This shows brittle wording dependence.
- Added input/output terms and changed phrasing may also alter TF-IDF weights. The present experiment cannot separate these effects.

Do not overwrite refreshed descriptions with old claims merely because accuracy improves. Any future factual restoration requires primary-source confirmation. No new source research was performed for this audit; observations compare the previously saved texts.

## One predefined next candidate
Represent customer + market in one TF-IDF channel and product + workflow + inputs + outputs in a second channel. Independently normalize each channel, concatenate with equal weights, and retain the same six quarter-weight indicators and logistic regression settings. This tests whether explicitly separating buyer/market context helps, without changing text, labels, indicators, thresholds or other hyperparameters.

Compare only against the existing refreshed indicator model on the identical 80 companies and saved folds. The candidate is exploratory development work, not a fresh test. It will not recover details absent from the descriptions.

Advance only if mean macro F1 and NDCG@10 both improve, with no decrease in mean Precision@10 or Medium recall. Otherwise retain it as a negative result. No parameter search or post-result revision of this rule. A positive development result still requires a new frozen prospective test before any deployment.

## Status
Audit completed and inputs hashed; all 1,600 saved predictions inspected programmatically. Ratings, evidence and website remain unchanged. Candidate specification recorded in next-experiment.json; candidate has not been trained in this audit. Historical test sets were not read. Earlier H12 recall failure remains relevant and is not superseded.

