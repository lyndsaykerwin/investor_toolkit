---
name: retention-analysis
description: Use when the user wants an investor-grade retention analysis of recurring or re-occurring revenue from customer-level data — building Gross / Net / Logo retention metrics, an MRR-or-ARR corkscrew rollforward, and a formula-driven Excel deliverable where every number traces back to the source. Triggers on "retention", "churn", "NRR", "GRR", "logo retention", "ARR corkscrew", "customer retention", or when a user uploads customer-level revenue (wide customer × month or long/tidy form). Not for forecasting, LTV/CAC, cohort-by-acquisition-month curves, or consumer/transactional churn.
---

# retention-analysis

Build a formula-driven retention workbook from customer-level recurring revenue. Preserve Raw Data verbatim, keep generated sheets unmerged, and return the workbook plus validation receipt.

## Runner-first workflow

For workbook and CSV sources, prefer the front-door runner:

`python3 scripts/run_retention.py --source <source.xlsx-or-csv> --out <Company>_Retention_<YYYY-MM>_to_<YYYY-MM>.xlsx --company "<Company>" --lookback 12`

The runner performs separate checkpointed steps: `survey.py` writes source findings, `source_normalize.py` writes canonical `customer_revenue_long_v1` CSV, `compute.py` writes independent expected values, `deliver.py` builds the workbook, LibreOffice recalculates when available, and `validate_workbook.py` writes `validation_receipt.json`.

If workbook reading stalls, rerun from the next safe checkpoint with `--from-step normalize`, `--from-step compute`, `--from-step deliver`, or `--from-step validate`. Keep normalization, compute, workbook generation, and validation as separate observable steps.

Ask one upfront confirmation question for source sheet, customer/date columns, MRR vs ARR, revenue filters, customer unit, comparison period, negatives, and actuals cutoff. Then build end-to-end and investigate failed checks before delivering.

Advanced fallbacks: run `survey.py --json --emit-config <path>` to inspect source shape, `source_normalize.py` to rebuild only the canonical CSV, `compute.py --lookback <n>` to regenerate expected values, `deliver.py` to rebuild only the workbook, and `validate_workbook.py` to reissue a read-only receipt. Use these for debugging only; the runner is the front door.

## Shared normalization boundary

Retention and bookings both need source survey and messy-workbook normalization. They should converge on the same canonical source-normalization interface, but they should not default to one combined workbook. Each skill keeps its own standalone workbook and validation receipt. A separate controller may package both outputs together with a manifest.
