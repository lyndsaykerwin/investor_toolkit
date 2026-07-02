# Investor Toolkit V1 Standalone Public Repo Plan

## Executive Summary

Investor Toolkit should ship v1 as a public, standalone skill bundle of working specialist analyses, not as a consolidated workbook platform.

The current specialist skills already solve the immediate user problem: turn messy investor diligence files into finance-grade standalone deliverables. Retention, ARR bookings, P&L standardization, customer concentration, and pipeline analysis each have their own workflow, verification gates, and workbook outputs.

The earlier "pack mode" architecture was trying to solve a future problem: combining several specialist analyses into one formula-linked consolidated workbook without breaking references. That may become valuable later, but it is not proven enough to justify building shared contracts, a workpack writer, and multi-skill formula stitching before users have the toolkit in hand.

The corrected v1 architecture is:

**Ship the standalone skills as-is, make the repo install cleanly for strangers, and make the orchestrator a thin router that runs existing skills without trying to stitch them together.**

## Product Bet

The v1 bet is distribution and feedback, not consolidated workbook infrastructure.

Investment firms may prefer:

- one clean standalone retention workbook;
- one standalone P&L cleanup workbook;
- several separate outputs they can review independently;
- a manually assembled IC packet;
- or eventually one combined workpack.

We do not know yet which behavior is common. Building a consolidated workbook engine now would assume the answer before usage tells us.

## What V1 Ships

V1 ships:

- standalone specialist skills;
- a public repo that installs and runs for users who are not Lyndsay;
- a thin `using-investor-toolkit` controller skill;
- routing manifest and QA receipt artifacts;
- no consolidated workbook writer;
- no shared pack-mode contract;
- no formula stitching across specialist outputs.

## What V1 Explicitly Does Not Ship

V1 does not ship:

- pack mode;
- a final workbook writer;
- shared workbook section contracts;
- multi-skill formula compilation;
- de-duplicated raw tabs across analyses;
- one combined P&L + retention + bookings + concentration workbook;
- a central schema that tries to own every skill's domain logic.

Those features are v2 candidates only if usage shows firms repeatedly combining outputs manually and asking for one workbook.

## Current Repo Context

The canonical editable repo is:

```text
investor-toolkit/
  README.md
  scripts/
    link-skills.sh
    check-links.sh
    sync-codex-plugin.sh
  skills/
    arr-to-bookings/
    customer-concentration-analysis/
    pipeline-analysis/
    retention-analysis/
    standardize-pnl/
    using-investor-toolkit/
    ...
  shared/
    Firm_Profile.md
    Investment_Themes.md
    Screening_Criteria.md
    research_rules.md
```

Today, `shared/` is a markdown/config folder for sourcing and firm-profile context. It should not become the home for Python shared code in v1.

The current local install scripts expose each skill folder to Claude/Codex discovery through symlinks. The public plugin manifest also points at the `skills/` directory. That means v1 should preserve self-contained skill folders and avoid new import paths that only work from Lyndsay's local filesystem.

## Public Repo Requirement

V1 must work for a new user from a fresh clone.

The repo should avoid:

- absolute paths such as `/Users/lyndsay/...`;
- imports that assume the repo root is on `PYTHONPATH`;
- hidden local plugin cache assumptions;
- docs that only describe Lyndsay's machine;
- test commands that only pass from one local directory.

Public install docs should use portable language:

```bash
git clone https://github.com/lyndsaykerwin/investor-toolkit.git
cd investor-toolkit
scripts/link-skills.sh
scripts/check-links.sh
```

Local examples may mention optional environment variables, but the main path should not require a user-specific folder.

## Corrected Orchestrator Role

The `using-investor-toolkit` skill should be a controller, not a packager.

It should:

- inventory files in a diligence folder;
- identify each file's likely domain by observed data shape;
- route each file to an existing specialist skill;
- run the specialist exactly as documented today;
- preserve each standalone output;
- create a routing manifest;
- create a QA receipt;
- list skipped and blocked files with reasons;
- leave consolidated workbook creation out of scope.

It should not:

- combine specialist workbook tabs;
- rewrite formulas;
- summarize specialist outputs into weaker tabs;
- create a front-sheet across outputs;
- deduplicate raw data across workbooks;
- rebuild domain analysis manually.

## Recommended V1 Workflow

1. User gives the agent a folder of company files.
2. `using-investor-toolkit` inventories the folder.
3. The controller routes each file:
   - P&L / income statement -> `standardize-pnl`
   - customer-level revenue history -> `retention-analysis`
   - ARR/MRR history with bookings question -> `arr-to-bookings`
   - current customer ARR/MRR/run-rate -> `customer-concentration-analysis`
   - opportunity/deal export -> `pipeline-analysis`
   - irrelevant file -> skipped with reason
   - unclear file -> blocked with explicit question
4. Each specialist produces its normal standalone deliverable.
5. The controller writes:
   - `ROUTING_MANIFEST.md`
   - `QA_RECEIPT.md`
   - optional `FOLLOW_UP_REQUESTS.md`
6. The final output is a folder of specialist artifacts, not one combined workbook.

## V1 Acceptance Criteria

V1 is complete when:

- a stranger can clone the repo and follow the README without Lyndsay-specific paths;
- `scripts/link-skills.sh` links all intended skills, including `using-investor-toolkit`;
- `scripts/check-links.sh` verifies all intended skill links, including `using-investor-toolkit`;
- plugin manifests are valid JSON and point at the public skill bundle;
- each specialist skill remains runnable standalone;
- `using-investor-toolkit` no longer instructs agents to produce one consolidated workbook;
- the controller requires every input file to end as `processed`, `included_as_source`, `skipped`, or `blocked`;
- the controller preserves standalone specialist outputs;
- no v1 docs promise a consolidated workbook;
- no new pack-mode infrastructure is introduced.

## Usage Signals To Watch Before Building V2

Build consolidated pack mode later only if usage shows repeated demand.

Useful signals:

- firms run multiple specialist skills on the same company and manually copy tabs together;
- users explicitly ask for "one workbook";
- users complain about switching between files;
- users ask for cross-analysis executive summary formulas;
- users ask for shared raw tabs across retention, bookings, and concentration;
- users ask for reusable diligence workpack templates.

If those signals appear, v2 can start with the two analyses users actually combine most often instead of all five.

## V2 Candidate: Consolidated Workpack

If v2 becomes justified, the right architecture is still:

- shared contracts;
- source registry;
- formula intent;
- final workbook writer;
- one final recalc;
- no intermediate workbook copy/paste.

But that should not be built until the user need is observed.

## CTO Feedback Requested

1. Is "standalone skills + thin router" the right v1 product boundary?
2. Is it acceptable for v1 to return multiple files instead of one workpack?
3. What is the minimum public install path we should support for first users?
4. Should v1 include a lightweight CLI smoke test, or is skill/plugin install verification enough?
5. What usage evidence would justify starting consolidated workpack v2?
