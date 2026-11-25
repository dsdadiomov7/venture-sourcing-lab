# Structured D7 development evidence

This version reorganizes 24 existing descriptions into product, explicit customer segment and workflow fields. Each populated field is an exact excerpt of the stored source-based paraphrase, not a verbatim quote from the company website. Source URLs and original access dates are preserved. No fresh source verification was performed.

Customer segments are only populated when explicitly named; an industry or workflow is not silently converted into a buyer. Economic buyers remain unadjudicated. Unknowns should guide later evidence collection, not be filled with guesses. Analyst workflow categories are not user labels and are excluded from model input.

Your original 5 High, 8 Medium and 11 Low applicability ratings are unchanged. Strategic-interest ratings and private notes are omitted from this modeling dataset; their original files remain intact. Funding and identity caveats remain metadata only. ClearOffice and Metaview retain unresolved issuer-mapping caveats.

Use only model_input_text as the structured feature input; reviewer_applicability is the target. Never flatten the entire JSON record into a prompt or vectorizer. Original description is retained for a controlled representation comparison. Product/workflow can repeat customer phrases; any gain may reflect weighting or field framing rather than new information.

comparison-plan.json records the proposed original/structured by TF-IDF/embedding comparison. It is not an executed experiment or a locked run configuration. No model was fitted, tuned or deployed. H8 remains excluded; its inspected errors informed the design and cannot serve as independent proof of revised-model improvement. Older test results remain unchanged.

Run research/scripts/structure_d7_evidence.py in a clean output directory to reproduce. The script refuses to overwrite this version and checks exact excerpt provenance, labels and prior-file integrity.
