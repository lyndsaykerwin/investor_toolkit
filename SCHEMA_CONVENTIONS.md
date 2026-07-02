# Investor Toolkit Schema Conventions

Investor Toolkit v1 uses standalone specialist skills. This file keeps their outputs consistently named without introducing shared runtime infrastructure.

## Rule

Prefer naming discipline over shared code. Do not create a shared Python package, pack contracts, or a consolidated workbook writer just to align field names.

## Bookkeeping Output (off by default)

The controller reports routing, QA, and follow-ups inline in its reply to the user. It does NOT write standalone bookkeeping files by default — those were clutter no one read.

Only when the user explicitly asks for a saved audit trail, use these filenames:

- `ROUTING_MANIFEST.md`
- `QA_RECEIPT.md`
- `FOLLOW_UP_REQUESTS.md`

Specialist skills keep their existing standalone workbook names and tabs.

## Per-Input Routing Status

Every input file in a controller run must end with one of:

- `processed` - a specialist skill produced a standalone deliverable from this file.
- `included_as_source` - the file was used as supporting evidence/source material for another output, but did not get its own standalone analysis.
- `skipped` - the file was intentionally excluded with a reason.
- `blocked` - the file appears relevant, but required data or user direction is missing.

Do not use `included as source` with spaces in machine-readable output. Use `included_as_source`.

## Source File Fields

Use:

- `source_file` for one source file path or display name.
- `source_files` for a list of source file paths or display names.

Avoid new aliases in user-facing output metadata:

- `input_path`
- `input_file`
- `file_path`
- `source_workbook`

It is acceptable to preserve third-party source column names inside raw extracted data. Normalize only Investor Toolkit-authored manifests, QA receipts, JSON summaries, and skill instructions.

## Blocked Metrics

When a metric cannot be produced, represent it as `blocked_metrics`:

```json
[
  {
    "metric": "pipeline_coverage",
    "reason": "Needs bookings target or quota for the period.",
    "needed_input": "Bookings target / quota for the period",
    "source_file": "pipeline_export.csv"
  }
]
```

If the skill writes human-readable markdown only, use the same fields as table columns:

| metric | reason | needed_input | source_file |
|--------|--------|--------------|-------------|
| pipeline_coverage | Needs bookings target or quota for the period. | Bookings target / quota for the period | pipeline_export.csv |

## Follow-Up Requests

When user action is required, represent it as `follow_up_requests`:

```json
[
  {
    "request": "Provide stage-to-probability mapping for weighted pipeline.",
    "reason": "Open opportunities do not include probability.",
    "source_file": "pipeline_export.csv",
    "blocks": ["weighted_pipeline"]
  }
]
```

If the skill writes human-readable markdown only, use the same fields as table columns:

| request | reason | source_file | blocks |
|---------|--------|-------------|--------|
| Provide stage-to-probability mapping for weighted pipeline. | Open opportunities do not include probability. | pipeline_export.csv | weighted_pipeline |

## QA Summary Minimum

The controller's QA summary (reported in chat by default; saved as `QA_RECEIPT.md` only on request) should state:

- invoked skill name;
- source files reviewed;
- output files created;
- workbook-open check result when workbook outputs exist;
- blocked metrics;
- follow-up requests;
- confirmation that no real company data was written into skill source folders.

## New Skill Checklist

Before a new Investor Toolkit skill is considered done:

- its user-facing metadata uses `source_file` / `source_files`;
- missing metrics are named `blocked_metrics`;
- user asks are named `follow_up_requests`;
- every controller-routed input can be marked `processed`, `included_as_source`, `skipped`, or `blocked`;
- standalone outputs are preserved;
- `scripts/smoke-public-install.sh` passes.
