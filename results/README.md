# Numerical records

- `reference/results.json` is a documented selection of the supplied result record, containing only methods and settings reported in the primary paper. It is preserved for comparison and is not a new execution.
- `reproduced/` contains newly generated results, logs, an execution manifest and verification summaries. Read the manifest before treating a checkpoint as complete.
- `reproduced/results.json` contains prior sensitivity, model comparison, price log-score comparisons and 14 reported simulation settings. Other JSON files record grid checks, CRPS comparisons, unit scenarios, intervals and count-source alternatives.

Counts and prices were not corrected. Numerical agreement, data provenance, scientific validity and permission to publish are separate questions; consult `docs/verification_report.md` and `data/provenance/`.
