# November 6: cutoff tuning did not solve the relevance problem

All four learned variants lost mean validation F0.5 and F1 when their cutoff was chosen using precision-focused inner validation. The original binary model moved from precision 59.2%, recall 85.7%, F1 70.0% to precision 58.4%, recall 65.7%, F1 61.0%. Mean false positives fell from 12.4 to 10.0, but false negatives rose from 3.0 to 7.2 per 36-company repeat. The structured binary model gained only 1.1 percentage points of precision while losing 17.6 points of recall. Do not adopt these selected cutoffs.

The keyword baseline remains the strongest classification comparator in this development sample (76.2% precision, recall and F1). No website behavior was changed.

## What the audit suggests

The original classifier repeatedly flags some Low-rated companies across all ten saved partitions. Axle receives positive contributions from policy, coverage and documents; Miter from benefits and HR; EliseAI from inquiries, voice, healthcare and health. Their descriptions concern different customers or workflows than the user's preferred opportunities. Broad vocabulary overlap is therefore a plausible source of false positives. These are linear-model contributions, not proof of a causal explanation or an error in the human labels. The intercept and other terms also contribute.

## Recommended next experiment

Use the existing development examples to test explicit, source-supported customer and workflow features against the text-only reference. Do not encode reviewer notes or post-hoc company-specific exclusions. Freeze the feature rules and comparison before running, with all learned preprocessing and parameter selection inside training folds. Structured text alone was already tested and was insufficient; merely adding headings is not a new solution.

Keep the model comparison limited and stop if the new representation does not justify its complexity. Freeze a final candidate before preparing a fresh, identity-disjoint evaluation set. Historical inspected F1/U5/H8 sets are not new independent tests. The 36-company sample and single reviewer remain substantial limitations. Repeated validation partitions do not increase the number of distinct companies.
