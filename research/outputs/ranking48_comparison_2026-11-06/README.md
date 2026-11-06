# Pairwise ranking experiment

See FINDINGS.md for the comparison and interpretation. Reproduce from repository root with `python research/scripts/compare_pairwise48.py`, then `python research/scripts/verify_pairwise48.py`. The runner refuses to replace an existing result directory; use a clean checkout when reproducing. No downloads or paid services are needed. Existing project Python dependencies suffice.

Inputs and fixed settings: ../ranking48_setup_2026-11-06/protocol.json. Predictions and metrics preserve the first run. Error audit uses prior classifier rankings. All data are development-only; no production changes.
