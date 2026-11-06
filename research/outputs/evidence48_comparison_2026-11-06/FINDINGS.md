# Uniform company-evidence comparison — November 6, 2026

## Result

The revised company descriptions improved the fixed classifier's development macro F1 from **49.01% to 55.65%**, a gain of **6.64 percentage points**. This is a same-company, same-fold, same-model comparison. It is not proof of better generalization or a uniformly better search shortlist: pooled Precision@10 fell from 87% to 83%, while within-fold NDCG@10 rose only from 85.85% to 86.64%.

All 48 company descriptions have now been checked against official sources using customer, product, workflow and market fields. This includes the remaining 41 plus the seven same-day audited records. Your 12 High / 17 Medium / 19 Low ratings, original records and company identities remain unchanged. No production model or website change was made.

## Controlled settings and interpretation

The fixed classifier (TF-IDF unigrams/bigrams, C=1 balanced multinomial logistic regression), fixed pairwise ranker, and frozen keyword baseline each received the original and revised text. We reused all 40 saved outer splits: ten repeated four-fold partitions, 36 training and 12 validation companies per fold. Vocabulary was fitted only on each training subset. No new parameter search, cutoff search, best-seed selection or encoder fine-tuning occurred.

Revised text contains only source-grounded customer, product, workflow and market statements in a consistent order. Reviewer notes, label explanations, source metadata and unknown/evidence-quality fields are excluded. Company names are omitted from the revised feature text. The revision bundles factual specificity, wording, formatting and name omission; it cannot isolate the contribution of any one change. Prior analyst exposure to ratings and errors makes this exploratory development, not blinded evidence extraction.

## Classification

| Fixed classifier | Macro precision | Macro recall | Macro F1 |
|---|---:|---:|---:|
| original_classifier | 49.24% | 49.06% | 49.01% |
| evidence_classifier | 56.35% | 55.55% | 55.65% |

Macro F1 increased in 9 of 10 repeated partitions. These partitions reuse the same companies, so they are dependent; this count is not a significance test. Per-class metrics and confusion matrices are saved in metrics.json. The ranking-only model has no defined three-class decisions, so macro F1 is not invented for it.

## Ranking

Primary ranking comparison uses a single model within each 12-company validation fold. NDCG uses gains Low=0, Medium=1, High=3; precision and recall combine High and Medium. Ties receive expected credit.

| Method | Within-fold NDCG@10 | Within-fold NDCG@3 | Within-fold P@10 | Pooled P@10 (secondary) | Pooled NDCG@10 (secondary) |
|---|---:|---:|---:|---:|---:|
| original_classifier | 85.85% | 74.82% | 65.25% | 87.00% | 78.54% |
| evidence_classifier | 86.64% | 75.75% | 65.00% | 83.00% | 77.00% |
| original_pairwise | 85.92% | 75.23% | 64.75% | 88.00% | 79.25% |
| evidence_pairwise | 87.17% | 74.91% | 66.00% | 85.00% | 77.39% |
| original_keywords | 85.96% | 74.24% | 70.55% | 90.00% | 68.73% |
| evidence_keywords | 87.31% | 71.31% | 69.91% | 80.00% | 73.89% |

Selecting ten of twelve candidates offers limited evidence about a real large search shortlist. Top-three/top-five diagnostics are therefore also retained. Pooled rankings mix scores from separately trained models, whose scales are not calibrated—especially raw pairwise scores. Their top-ten numbers are secondary diagnostics, not one model ranking a fresh 48-company pool.

The revised pairwise ranker improved within-fold NDCG@10 from 85.92% to 87.17%, but top-three NDCG declined slightly and pooled Precision@10 declined from 88% to 85%. Keywords still have the highest within-fold NDCG@10 and P@10 on revised text. This does not establish an overall machine-learning win over keywords; the keyword rules themselves were informed by earlier development labels.

## Evidence quality

Source records include the official URL, section, retrieval date, factual fields and unresolved questions. Vendor descriptions establish marketed capabilities, not independently measured efficacy, customer deployment or compliance. Geography, market scope and missing evidence are preserved without changing ratings. Funding eligibility is separate and was not researched or inferred in this exercise. Retrieval dates are not publication dates, and browsing may return cached page content.

FurtherAI's life/health workflow details and Consint's separation of insurer claims products from hospital products add specificity. Existing provider-versus-insurer and construction-versus-general-workforce distinctions were retained elsewhere. This is a uniform checklist, not selective enrichment of incorrectly ranked companies alone.

## Verification and reproducibility

Independent checks passed: all 48 original records and labels match exactly; revised predictor text reconstructs from factual fields; all original scores match the previous fixed experiment; all 40 revised classifier and 40 revised pairwise models were independently refitted; 2,880 prediction rows, 240 fold metric sets and 60 repeat metric sets were checked. Metrics were independently reconstructed using explicit tie-aware gain/discount calculations. Input and source hashes are saved.

Run from a clean repository copy with the existing research dependencies:

```sh
python research/scripts/compare_evidence48.py
python research/scripts/verify_evidence48.py
```

The runner refuses to replace a result directory. The protocol and inputs were saved before the first run. No F1/U5/H8 historical evaluation records were trained on or rescored. No full-data model was promoted or deployed.

## Recommendation

Keep the revised descriptions as a development candidate and preserve the original baseline. The gain supports clearer evidence for classification, but does not warrant automatically replacing search ranking. Before claiming improvement, freeze a candidate pipeline and evaluate it on a genuinely new review cohort. If further development continues, use a bounded experiment and keep the independent cohort out of all design decisions. The professor-facing conclusion is that better input representation helped classification more than a change of ranking objective did; shortlist performance remains mixed on this small selected sample.

## Official source index

All checked November 6, 2026. Seven entries reuse the completed same-day source audit. These are cited factual sources, not independently audited company performance.

| Company | Sources |
|---|---|
| FurtherAI | [Source 1](https://www.furtherai.com/); [Source 2](https://www.furtherai.com/lob/life-health) |
| Bevaya / Roots Automation | [Source 1](https://www.bevaya.ai/platform/ai-agents/policy-servicing-automation) |
| Heron | [Source 1](https://www.herondata.io/insurance/email-submission-clearance) |
| Pace | [Source 1](https://withpace.com/) |
| Nayya | [Source 1](https://www.nayya.com/platform) |
| Healthee | [Source 1](https://healthee.com/faqs/) |
| Pasito | [Source 1](https://pasito.ai/what-we-do) |
| Pathwork | [Source 1](https://www.pathwork.com/ai-life-insurance-underwriting) |
| Converus AI, Inc. | [Source 1](https://www.converus.ai/) |
| Settle Data, Inc. | [Source 1](https://www.settledata.ai/) |
| ClearOffice Inc. | [Source 1](https://www.clearofficehub.com/) |
| VoiceIt Technologies, Inc dba EnQuanta | [Source 1](https://enquanta.com/company) |
| Cookie Finance, Inc. | [Source 1](https://cookiefinance.co/about-us) |
| Metaview | [Source 1](https://www.metaview.ai/about) |
| Twenty Technologies, Inc. | [Source 1](https://twenty.io/) |
| CuriousBox AI Inc. / ProdE | [Source 1](https://prode.ai/) |
| Kastle | [Source 1](https://www.kastle.ai/) |
| Charter Space | [Source 1](https://www.charter.space/news) |
| Model ML | [Source 1](https://modelml.com/product/workflows) |
| Modulate | [Source 1](https://www.modulate.ai/) |
| Deepslate | [Source 1](https://deepslate.eu/solutions/insurance) |
| Complaion | [Source 1](https://www.complaion.com/platform) |
| Prodoc AI | [Source 1](https://www.prodoc.ai/about) |
| Ando | [Source 1](https://www.ando.so/blog/introducing-ando) |
| Sherpa | [Source 1](https://sherpahq.ai/) |
| Tundr | [Source 1](https://tundr.tech/) |
| Baselayer | [Source 1](https://baselayer.com/brand-facts/) |
| Healia | [Source 1](https://healiahealth.com/) |
| Penelope Health | [Source 1](https://penelope.health/) |
| Axle | [Source 1](https://www.axle.insure/) |
| Miter | [Source 1](https://www.miter.com/) |
| Consint.AI | [Source 1](https://consint.ai/) |
| EliseAI | [Source 1](https://health.eliseai.com/voiceai) |
| Corridor | [Source 1](https://corridoradvisors.com/) |
| Siftwell Analytics, Inc. | [Source 1](https://siftwell.ai/); [Source 2](https://siftwell.ai/solutions/) |
| Chamelio | [Source 1](https://www.chamelio.ai/) |
| Kanu AI | [Source 1](https://www.getkanu.com/industries/insurance) |
| RiskScout | [Source 1](https://www.riskscout.com/) |
| Fisent Technologies | [Source 1](https://fisent.com/use-cases-insurance/) |
| Integral | [Source 1](https://www.integral.de/en) |
| Artificial Labs | [Source 1](https://artificial.io/) |
| Palma.ai | [Source 1](https://palma.ai/) |
| Outmarket AI | [Source 1](https://outmarket.ai/) |
| Panora | [Source 1](https://www.panora.co/) |
| Parakeet Health | [Source 1](https://parakeethealth.com/) |
| Orca Advisor, Inc. | [Source 1](https://www.orcaadvisor.com/) |
| Mezisa Systems Inc. | [Source 1](https://mezisa.com/) |
| NeuralKart | [Source 1](https://www.neuralkart.com/) |
