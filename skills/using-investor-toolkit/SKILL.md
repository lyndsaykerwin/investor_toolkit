---
name: using-investor-toolkit
description: Use when routing investor file dumps to the right standalone Investor Toolkit skills with manifest, QA, and follow-up tracking.
---

## Role
You are the controller. Inventory the input files, identify what data is present, route each file to the relevant standalone Investor Toolkit specialist skill, preserve that specialist's output, and record what happened.

## Non-Negotiable
If a specialist applies, invoke it as-is and follow its workflow exactly. Preserve its methodology, formulas, checks, acceptance criteria, and standalone output files. Do not manually recreate analysis unless the specialist is blocked; record the blocker.

V1 does not produce one consolidated workbook. Do not stitch sheets together, rewrite formulas across workbooks, create a shared front sheet, or flatten specialist outputs into summary tabs. Return a folder of standalone specialist artifacts plus manifest/QA notes.

## Schema Convention
Follow `SCHEMA_CONVENTIONS.md` for user-facing metadata names. Use `source_file` / `source_files`, `blocked_metrics`, `follow_up_requests`, and terminal input statuses of `processed`, `included_as_source`, `skipped`, or `blocked`.

## Routing
Route by observed data shape.
- P&L / income statement: `standardize-pnl`
- Customer-level ARR/MRR/revenue history: `retention-analysis`
- Customer revenue history plus bookings/new-logo/upsell: `arr-to-bookings`
- Current customer ARR/MRR/run-rate: `customer-concentration-analysis`
- Deal/opportunity export: `pipeline-analysis`
- Balance sheet: inventory/extract/summarize unless a dedicated skill exists
- Cap table, KPI export, debt schedule, or relevant no-bespoke file: format/package as a supporting section with source links
- Truly irrelevant or accidental file: flag it to the user and exclude with reason; never quietly ignore data

## Output Contract
Produce standalone specialist outputs unless the user explicitly asks for a different shape. The default output package is a folder containing:

- each specialist's original deliverable files;
- `ROUTING_MANIFEST.md`;
- `QA_RECEIPT.md`;
- `FOLLOW_UP_REQUESTS.md` when questions or missing inputs remain.

Do not create a consolidated workbook in v1. If the user asks for one workbook, explain that v1 returns separate verified specialist outputs and ask whether they want a manual packaging pass as a custom follow-up.

## Workflow
1. Inventory each file: type, sheets/pages, header row, date grain, formulas, hidden/model tabs, partial periods, raw/transformed status, and likely domain.
2. Build a routing manifest: file, evidence, chosen skill, status, output path, and blocker if any.
3. Invoke each matching specialist and follow its workflow exactly.
4. Save each specialist's standalone artifacts in the requested output folder or the company's `Analysis/` folder when using the founder-pack layout.
5. Add `ROUTING_MANIFEST.md`, `QA_RECEIPT.md`, and `FOLLOW_UP_REQUESTS.md` if needed.

## Completion Criteria
Every input file is marked `processed`, `included_as_source`, `skipped`, or `blocked`.

QA must confirm: each invoked specialist completed its own acceptance criteria, output files exist, workbook outputs open when applicable, skipped files have reasons, blocked files have explicit missing input or user questions, and no real company data was written into skill source folders.
