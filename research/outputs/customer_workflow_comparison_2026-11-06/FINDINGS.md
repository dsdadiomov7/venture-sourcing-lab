# Findings and project decision

Adding the fixed customer/workflow feature block increased pooled Precision@10 from 70.0% to 78.0%, but reduced three-class macro F1 from 40.7% to 31.2% and NDCG@10 from 68.6% to 60.5%. Within-fold NDCG@3 also declined, from 65.4% to 63.3%. Features alone performed worse on macro F1 (29.7%). This is a mixed tradeoff, not an overall improvement. Do not promote this revision to the website or claim that feature engineering beat the reference.

P@10 counts High and Medium equally; NDCG rewards High more than Medium and their ordering. Those objectives can move in opposite directions. The High/Medium/Low macro F1 here must not be compared directly with the binary F1 scores reported in prior experiments.

Customer fields are unknown in 15 of 36 companies. Lexical indicators may be too sparse or coarse for this sample, but the experiment does not isolate missingness as the cause of the lower scores. The dictionaries were designed after inspecting development errors, so this is exploratory feature engineering. Pooled rankings combine out-of-fold predictions from different models; they are not final-test rankings.

## How this answers the proposal

The proposal asks whether NLP/ML improves strategic relevance screening over keywords, and calls for error analysis and a documented revision. We tested an explicit hypothesis: customer/workflow evidence could help distinguish broad vocabulary overlap from relevant business use cases. The fixed ablation did not support an overall gain. This negative result is part of the research findings, not a reason to change labels or keep tuning until a positive result appears.

## Next milestone

Stop this feature search. Consolidate the keyword, traditional classifier, embedding and local-LLM pipelines under the same frozen labeling scope and evaluation definitions. Define how the keyword method maps to three-class labels without using final-test answers. Verify that each method produces the required predictions and captures runtime, failures and citation evidence. Freeze the candidate versions before selecting and labeling a fresh identity-disjoint final evaluation set large enough for K=20. Use a single fitted model per method on that set; do not pool fold-specific ranking scores as the final result.

The final submission must still distinguish strategic applicability from funding eligibility, document corpus and reviewed-company counts, audit extraction and deduplication, evaluate LLM factuality, and report operational value only where measured. Preserve the user's single-reviewer decision and disclose the deviation from the later proposal's two-reviewer design. Do not claim agreement statistics, a 300-company current-rubric training sample, or complete proposal compliance without evidence.

The proposal alignment note is in ../customer_workflow_setup_2026-11-06/proposal_alignment.md. No new deployment, final-test scoring, embeddings run or LLM run was performed here.
