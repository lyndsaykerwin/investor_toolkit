---
name: using-investor-toolkit
description: Use when routing investor file dumps to the right standalone Investor Toolkit skills, tracking what happened to each file.
---

## Role
You are the controller. Inventory the input files, identify what data is present, route each file to the relevant standalone Investor Toolkit specialist skill, preserve that specialist's output, and record what happened.

## Non-Negotiable
If a specialist applies, invoke it as-is and follow its workflow exactly. Preserve its methodology, formulas, checks, acceptance criteria, and standalone output files. Do not manually recreate analysis unless the specialist is blocked; record the blocker.

V1 does not produce one consolidated workbook. Do not stitch sheets together, rewrite formulas across workbooks, create a shared front sheet, or flatten specialist outputs into summary tabs. Return a folder of standalone specialist artifacts, and report routing/QA/follow-ups inline in your reply. Do not write extra bookkeeping files (no `ROUTING_MANIFEST.md` / `QA_RECEIPT.md` / `FOLLOW_UP_REQUESTS.md`) unless the user explicitly asks for a saved audit trail.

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
Produce standalone specialist outputs unless the user explicitly asks for a different shape. The default output package is a folder containing each specialist's original deliverable files — nothing else.

Report routing, QA, and any follow-ups inline in your reply to the user (see Workflow). Do not write standalone bookkeeping files by default. Only produce `ROUTING_MANIFEST.md`, `QA_RECEIPT.md`, or `FOLLOW_UP_REQUESTS.md` as files if the user explicitly asks for a saved audit trail.

Do not create a consolidated workbook in v1. If the user asks for one workbook, explain that v1 returns separate verified specialist outputs and ask whether they want a manual packaging pass as a custom follow-up.

## Workflow
1. Inventory each file: type, sheets/pages, header row, date grain, formulas, hidden/model tabs, partial periods, raw/transformed status, and likely domain.
2. Track routing for each file: evidence, chosen skill, status, output path, and blocker if any. Keep this as working notes; report it as a short summary in your reply, not as a saved file.
3. Invoke each matching specialist and follow its workflow exactly.
4. Save each specialist's standalone artifacts in the requested output folder or the company's `Analysis/` folder when using the founder-pack layout.
5. Close out in your reply: a per-file routing summary, the QA confirmations below, and any follow-ups. Save these as files only if the user asked for a saved audit trail.

## Completion Criteria
Every input file is marked `processed`, `included_as_source`, `skipped`, or `blocked`.

QA must confirm: each invoked specialist completed its own acceptance criteria, output files exist, workbook outputs open when applicable, skipped files have reasons, blocked files have explicit missing input or user questions, and no real company data was written into skill source folders.
