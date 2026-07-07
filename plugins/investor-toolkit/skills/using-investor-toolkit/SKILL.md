---
name: using-investor-toolkit
description: Use when the user asks to run Investor Toolkit across a file dump, sample pack, company folder, or multiple finance/customer files; routes each file to the right standalone Investor Toolkit skill and tracks what happened.
---

## Role
You are the controller. Inventory each input, route it by evidence to the relevant standalone Investor Toolkit specialist skill, preserve that skill's output, and report what happened.

## Operating Rules
Invoke matching specialists as-is. Keep their methodology, formulas, checks, acceptance criteria, and deliverable files intact. When blocked, record the blocker.

Package standalone specialist artifacts by default. Keep routing, QA, and follow-ups as working notes, summarize them inline, and save audit files only on request. For a requested combined workbook, offer a custom packaging pass after the verified specialist outputs exist.

## Schema Convention
Use `SCHEMA_CONVENTIONS.md` only for names in the routing/status summary: `source_file` / `source_files`, `blocked_metrics`, `follow_up_requests`, and statuses of `processed`, `included_as_source`, `skipped`, or `blocked`.

## Routing
Route by observed data shape.
- P&L / income statement: `standardize-pnl`
- Customer-level ARR/MRR/revenue history: `retention-analysis`
- Customer revenue history plus bookings/new-logo/upsell: `arr-to-bookings`
- Current customer ARR/MRR/run-rate: `customer-concentration-analysis`
- Deal/opportunity export: `pipeline-analysis`
- Balance sheet: `finance-formatting`
- Cap table, KPI export, debt schedule, or relevant no-bespoke spreadsheet: `finance-formatting`
- Truly irrelevant or accidental file: exclude with reason

## Workflow
1. Inventory each file: type, sheets/pages, header row, date grain, formulas, hidden/model tabs, partial periods, raw/transformed status, and likely domain.
2. Track routing for each file: evidence, chosen skill, status, output path, and blocker if any. Keep this as working notes; report it as a short summary in your reply, not as a saved file.
3. Invoke each matching specialist and follow its workflow exactly.
4. Save each specialist's standalone artifacts in the requested output folder or the company's `Analysis/` folder when using the founder-pack layout.
5. Close out in your reply: a per-file routing summary, the QA confirmations below, and any follow-ups. Save these as files only if the user asked for a saved audit trail.

## Completion Criteria
In the working routing notes and closeout summary, every input file is marked `processed`, `included_as_source`, `skipped`, or `blocked`.

QA must confirm: invoked specialists completed acceptance criteria, output files exist, workbook outputs open when applicable, skipped files have reasons, blocked files have missing inputs or user questions, and skill source folders contain no real company data.
