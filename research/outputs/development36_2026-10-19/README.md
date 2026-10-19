# Development dataset: 36 companies

24 D7 companies plus 12 newly reconciled D8 identities. Labels: 10 High, 11 Medium, 15 Low (21 binary positives). One current row per identity; old U4/D6 labels remain in their original files. Reviewer notes, strategic priority and relationship details are excluded from this dataset.

Use only original_description OR structured_description as text input. Applicability is the target; never flatten the full row into features. Company/source/identity metadata is for traceability and grouping, not predictors. D8 original_description is a narrative assembled from the refreshed product/customer/workflow fields, not a historical source snapshot. This difference can introduce batch/style effects.

Identity checks found no stored-key overlaps within these 36 or with F1/U5/H8. No model has been trained on this version. Future comparison must use fixed company-grouped development splits and fit preprocessing within folds. Any selection or tuning remains development-only. More rows and changed descriptions mean results cannot be interpreted as a controlled before/after model improvement over D7. H8 errors informed later development; do not reuse H8 as an independent test of a revised model.

User notes mentioning legal concerns or proposed underwriting/claims/Colonial Life uses are not verified legal conclusions or product facts. They remain in the private labels file only. New labels are preserved as submitted without claiming inter-rater reliability.
