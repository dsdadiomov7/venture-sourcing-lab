# Model refinement: error analysis and training-data audit

October 16, 2026. Diagnosis only: no retraining, threshold changes, new labels or deployment. H8 now informs future development decisions and cannot be reused as independent evidence of their improvement. Its first results remain unchanged.

## What failed

The classifier made six false-positive and one false-negative decisions among 22 scorable H8 records. All false positives scored between 0.506 and 0.535; Relay, the false negative, scored 0.488. These scores are not calibrated probabilities of investment suitability. A cutoff chosen after seeing these labels would be test-set tuning.

| Company | Human label | Score | Error | Largest positive logit contributions |
|---|---|---:|---|---|
| Maase Inc. | Low | 0.521 | false_positive | systems (+0.053), ai (+0.033), infrastructure (+0.025), operations (+0.007) |
| Swarm Defense Technologies, Inc. | Low | 0.524 | false_positive | include (+0.059), systems (+0.053), software (+0.014), operations (+0.007) |
| Varda Space Industries | Low | 0.506 | false_positive | processing (+0.027), systems (+0.026), screening (+0.023), work (+0.021) |
| Apogee Semiconductor, Inc. | Low | 0.506 | false_positive | include (+0.069), management (+0.033) |
| Relay | Medium | 0.488 | false_negative | tools (+0.029), conversations (+0.019), provides voice (+0.019), voice (+0.019) |
| EUCLYD | Low | 0.535 | false_positive | ai (+0.028), systems (+0.027), systems ai (+0.023), models (+0.022) |
| Voltaback | Low | 0.521 | false_positive | records (+0.023), management (+0.022), tracking (+0.022), reimbursement (+0.021) |

The contribution is TF-IDF feature value multiplied by its fitted coefficient. The sum of all contributions plus the intercept reproduces each saved score exactly. It explains the model calculation, not why the reviewer chose a rating.

Generic wording drives several mistakes. Maase and EUCLYD receive positive contributions from AI, systems and infrastructure. Swarm and Apogee receive a substantial contribution from “include,” despite military or space context. Varda picks up processing, systems and screening. Voltaback resembles business automation through records, reimbursement and management. Relay loses score through operational and platform despite positive contributions from tools and conversations. These are hypotheses about weak generalization, supported by the saved linear weights; they do not justify company-specific exceptions.

## Training-data audit

| Development source | High | Medium | Low |
|---|---:|---:|---:|
| SEC-containing | 0 | 4 | 4 |
| news-only | 0 | 3 | 5 |
| targeted-discovery | 5 | 1 | 2 |

Only 24 companies trained the final model. All five High examples came from targeted discovery. SEC examples contain four Medium and four Low; news contains three Medium and five Low. This creates a source-selection imbalance even though source is not itself a predictor: description wording and use-case mix can still differ. Repeated cross-validation does not create more independent companies.

D7 combines core insurance/benefits with adjacent recruiting, engineering, data and financial workflows into one positive class. That is a heterogeneous target for 13 positive examples. Labels are one reviewer’s judgments; earlier reviews use different semantics and cannot be silently pooled. Strategic interest and private notes remain separate. ClearOffice and Metaview issuer associations were previously flagged as unresolved; company capability evidence does not prove a financing match.

H8 has eight missing descriptions (seven SEC, one news), including two relevant labels. Neither word features nor embeddings solve missing evidence. The model found 3/4 scorable positives but 3/6 overall. Reviewer notes must not be substituted for verified company descriptions.

## Refinement plan, in order

1. Standardize evidence on a separate development set: product, buyer/customer type, supported workflow, industry, primary-source URL and checked date. Keep unknowns explicit. Add use-case tags as analyst annotations, not invented human relevance labels. Maintain separate funding eligibility and strategic-interest fields.

2. Expand development coverage with independently sourced examples: insurance/benefits operations, transferable corporate workflows, and difficult negatives that also describe AI or automation. Include hardware/industrial, clinical care and consumer products as contrast cases. Exclude all H8 identities plus earlier protected F1/U5 companies. Do not select only easy positives or make company-name rules. No new human-review batch is needed for this audit; any later labels should answer a defined coverage gap.

3. Compare the fixed word-TF-IDF baseline with an embedding-based linear classifier on exactly the same development records and labels. Check the locally available embedding checkpoint before use. Fit preprocessing and classifiers within company-grouped training folds. Keep this an exploratory comparison until tested independently.

4. Examine threshold trade-offs using development-only validation. Define acceptable review workload and recall before selecting a threshold. Use nested validation or separate tuning/validation data if choosing hyperparameters and reporting performance. Report all attempted candidates; do not choose a favorable split. A higher threshold may reduce false positives and lose useful companies. Do not infer a threshold from H8 scores.

5. Report source-specific coverage, precision/recall, ranking quality, and relevant companies missed through missing evidence. Preserve the H8 result as evidence for the original frozen model. If a revised-model improvement claim is later needed, evaluate once on a newly frozen independent sample. Do not automatically start another labeling cycle.

## What we should build next

Create the structured development evidence table and coverage checklist first, using the existing 24 companies. Preserve original descriptions in a versioned dataset. This is data preparation, not a claimed model improvement. Then establish the development comparison protocol before training candidates.

For the capstone, this audit supports a concrete finding: broad text similarity can retrieve opportunities missed by fixed keywords, but sparse labels, generic language and incomplete enrichment limit precision and end-to-end recall. The small H8 sample cannot establish a reliable population advantage.
