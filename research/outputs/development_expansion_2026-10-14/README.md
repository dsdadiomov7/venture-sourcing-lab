# Development expansion D7 — 2026-10-14

24 additional examples: eight SEC-containing, eight archived news, eight targeted discovery. With D6, this creates 32 examples for the new development collection; only D6 has submitted ratings. No model has been retrained.

Open review.html and start with batch 1 (eight companies). Answer here in the conversation or use the optional form and download its JSON. No Python, model download or terminal is needed for labeling.

Rate public capability fit separately from organizational interest. High means direct supported insurance/benefits use; Medium means an evidenced adjacent capability with a concrete plausible workflow; Low means no supported fit; Unknown means insufficient evidence. Do not lower capability fit just because an internal solution exists. Strategic priority is optional and kept separate. Reviewer labels are blank and no model recommendations are shown.

Selection is purposeful and source-enriched. The targeted-discovery lane is not evidence of recent funding or Series B-or-earlier eligibility. It must not be mixed with the collector sample when reporting population precision, recall or source coverage. Company pages are vendor claims, not independent product validation. Current descriptions postdate the archived October 9 collector snapshot and are intended only for this development exercise.

Funding events remain separate from business descriptions. SEC sold amounts are retained only within original archived events, never promoted to round sizes. Charter Space has a company-announced September 30 Seed round. Kastle has a company-supported Series A but no independently confirmed date in this pass. Other stage information remains Unknown even when unverified archived headlines assert a stage. No current open raise is established.

ClearOffice and Metaview have supported company descriptions but their exact SEC issuer associations require additional identity diligence. Their descriptions can be reviewed; do not treat their filing-to-brand matches as confirmed financing evidence. Twenty Technologies (twenty.io) is distinct from Twenty CRM. Roots Automation/Bevaya is one company, supported by its May 28 company release.

The build rejects overlaps with the prior exclusion registry, F1, U5 and D6 using company aliases, SEC CIKs, source URLs and known official domains. Unknown aliases can still evade these checks. All prior files remain unchanged. This packet is development-only, not a new test. Do not retrain on F1/U5 or change their original results.

Next: obtain labels, check label consistency, inspect class/source balance, then run a versioned development experiment with company-grouped cross-validation. A separate future untouched test is needed to evaluate changes; do not advertise development metrics as final-test improvement. Preserve the user's single-reviewer decision.

Build once from the repository root: `python research/scripts/prepare_development_expansion.py`. It uses existing research dependencies and refuses to overwrite the saved output.
