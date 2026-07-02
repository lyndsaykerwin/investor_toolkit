# Investor Toolkit Pack-Mode Execution Graph Implementation Plan

> **Superseded for v1:** Do not execute this pack-mode plan for the initial public release. V1 ships standalone specialist skills plus a thin router. Revisit consolidated pack mode only after usage shows firms repeatedly need one combined workbook. See `docs/superpowers/plans/2026-07-01-investor-toolkit-v1-standalone-public-cto-plan.md` and `docs/superpowers/plans/2026-07-01-investor-toolkit-v1-public-standalone-implementation.md`.

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a deterministic pack-mode execution graph so Investor Toolkit skills can run their domain analysis once, emit validated section contracts, and let one consolidated workpack writer create and verify the final workbook.

**Architecture:** Keep each specialist skill as the owner of its domain math and standalone workbook. Add shared pack-mode primitives for source identity, segment manifests, formula intent, checks, lineage, and section contracts. Migrate one skill first, prove standalone and pack-mode results reconcile, then add the final workpack writer and convert the remaining skills one at a time.

**Tech Stack:** Python, openpyxl, pydantic or dataclasses plus explicit validators, LibreOffice headless recalc, pytest, existing Investor Toolkit skills under `/Users/lyndsay/Documents/Agent_Skills/investor-toolkit`.

---

## Non-Negotiable Boundaries

- Do not flatten specialist outputs into weak summary tabs.
- The controller owns inventory, routing, sequencing, packaging, source maps, and final QA.
- Specialist skills own domain math, checks, classification logic, and standalone workbook shape.
- Pack mode must not create or verify intermediate standalone workbooks once a skill has a real section-contract path.
- During migration, standalone workbook outputs may remain as fallback/debug artifacts until the matching pack-mode contract has golden fixture parity.
- Shared schemas must be shared primitives, not one mega-schema for every finance domain.
- Domain-owned schemas stay inside the specialist skill unless at least two skills truly need the same concept.
- Domain math checks happen before packaging; LibreOffice workbook recalc happens once at the final artifact level, preferably on a throwaway verification copy.

## Shared vs Domain-Owned Schema Boundary

Shared primitives belong in `shared/pack_contracts/`:

- `SourceFile`
- `SourceTable`
- `SourceSheet`
- `SourceRegistry`
- `SegmentManifest`
- `UnitVerdict`
- `FormulaIntent`
- `FormulaDependency`
- `CheckSpec`
- `SectionContract`
- `SectionTabSpec`
- `SourceLineage`
- `BlockedMetric`
- `FollowUpRequest`
- `QAReceipt`
- `RoutingManifest`

Domain schemas stay in each skill:

- `skills/retention-analysis`: corkscrew semantics, GRR/NRR/logo calculations, segment blending rules.
- `skills/arr-to-bookings`: new-logo vs upsell ACV logic, quarterly grouping, bookings classifications.
- `skills/standardize-pnl`: P&L line hierarchy, subtotal membership, stated-vs-computed checks.
- `skills/customer-concentration-analysis`: current-value selection, Top 10 concentration ranking, remaining-customer formulas.
- `skills/pipeline-analysis`: stage probability, weighted pipeline, coverage, stage/product split.

The pack writer may compile domain-emitted `FormulaIntent` objects into final workbook formulas, but it must not recalculate domain metrics from scratch.

## File Structure

Create:

- `shared/pack_contracts/__init__.py` - public imports for pack contracts.
- `shared/pack_contracts/models.py` - shared dataclasses or pydantic models.
- `shared/pack_contracts/validation.py` - structural validators for source registry, section contracts, and formula dependencies.
- `shared/pack_contracts/source_registry.py` - stable source IDs, sheet naming, raw/source tab allocation.
- `shared/pack_contracts/units.py` - shared unit-detection interface and reusable verdict model.
- `shared/pack_contracts/fixtures.py` - small fixture helpers for tests.
- `tests/pack_contracts/test_models.py` - model validation tests.
- `tests/pack_contracts/test_source_registry.py` - source ID and sheet-name collision tests.
- `tests/pack_contracts/test_validation.py` - formula dependency and section-contract validation tests.
- `shared/workpack_writer/__init__.py` - public writer imports.
- `shared/workpack_writer/writer.py` - final workbook writer.
- `shared/workpack_writer/formulas.py` - formula intent compiler.
- `shared/workpack_writer/qa.py` - final workbook structural QA and recalc-copy verification.
- `tests/workpack_writer/test_formula_compiler.py` - formula compilation tests.
- `tests/workpack_writer/test_writer_smoke.py` - one-section final workbook smoke tests.
- `tests/workpack_writer/test_final_qa.py` - final workbook QA tests.

Modify:

- `skills/using-investor-toolkit/SKILL.md` - describe pack mode as deterministic section-contract packaging, not workbook-copy packaging.
- `skills/retention-analysis/scripts/compute.py` - expose a pack-mode JSON/domain check output if not already sufficient.
- `skills/retention-analysis/scripts/deliver.py` - add a pack-section output path for the pilot migration.
- `skills/retention-analysis/SKILL.md` - document standalone mode and pack mode.
- `skills/customer-concentration-analysis/scripts/detect_unit.py` - lift reusable unit verdict logic into `shared/pack_contracts/units.py` while preserving current CLI behavior.
- Later migrations: `skills/arr-to-bookings/scripts/arr_to_bookings.py`, `skills/standardize-pnl/scripts/build_pnl_workbook.py`, `skills/customer-concentration-analysis/scripts/build_concentration.py`, `skills/pipeline-analysis/scripts/analyze_deals.py`.

## Phase 0: Preflight and Baseline

### Task 0.1: Capture Current Behavior

**Files:**
- Read: `skills/using-investor-toolkit/SKILL.md`
- Read: `skills/retention-analysis/SKILL.md`
- Read: `skills/retention-analysis/scripts/compute.py`
- Read: `skills/retention-analysis/scripts/deliver.py`
- Read: `skills/arr-to-bookings/SKILL.md`
- Read: `skills/standardize-pnl/SKILL.md`
- Read: `skills/customer-concentration-analysis/SKILL.md`
- Read: `skills/pipeline-analysis/SKILL.md`

- [ ] Record the current standalone command for each specialist.
- [ ] Record the current verification command for each specialist.
- [ ] Record the exact workbook tabs each specialist promises today.
- [ ] Record which scripts already separate survey/compute/deliver behavior.
- [ ] Confirm the existing controller requires every input file to end as `processed`, `included as source`, `skipped`, or `blocked`.
- [ ] Do not edit behavior in this task.

Expected output: a short markdown note at `docs/superpowers/plans/2026-07-01-pack-mode-baseline-notes.md`.

### Task 0.2: Add Initial Test Harness

**Files:**
- Create: `tests/pack_contracts/test_repo_imports.py`

- [ ] Add a smoke test that imports future shared packages.

```python
def test_pack_contract_modules_import():
    import shared.pack_contracts
    import shared.workpack_writer

    assert shared.pack_contracts is not None
    assert shared.workpack_writer is not None
```

- [ ] Run: `python3 -m pytest tests/pack_contracts/test_repo_imports.py -q`
- [ ] Expected before implementation: fail because modules do not exist.
- [ ] Commit after the minimal package files are added and the test passes.

## Phase 1: Shared Pack-Contract Primitives

### Task 1.1: Define Shared Models

**Files:**
- Create: `shared/pack_contracts/models.py`
- Create: `shared/pack_contracts/__init__.py`
- Test: `tests/pack_contracts/test_models.py`

- [ ] Define explicit shared models for source identity, formula intent, checks, lineage, section tabs, blocked metrics, follow-ups, section contracts, routing manifests, and QA receipts.
- [ ] Use simple Python types. Prefer dataclasses unless the repo already has pydantic pinned and used locally.
- [ ] Add tests that reject missing section names, duplicate tab names inside a section, missing source IDs, and checks without expected outcomes.
- [ ] Run: `python3 -m pytest tests/pack_contracts/test_models.py -q`

Minimum model fields:

```python
SourceFile:
    source_id: str
    path: str
    kind: str
    original_name: str
    sha256: str | None

FormulaIntent:
    formula_id: str
    kind: str
    target_label: str
    dependencies: list[str]
    expression_template: str

CheckSpec:
    check_id: str
    label: str
    formula: FormulaIntent
    expected: str

SectionContract:
    section_id: str
    skill_name: str
    section_name: str
    tabs: list[SectionTabSpec]
    formulas: list[FormulaIntent]
    checks: list[CheckSpec]
    lineage: list[SourceLineage]
    follow_ups: list[FollowUpRequest]
    blocked_metrics: list[BlockedMetric]
```

### Task 1.2: Add Source Registry

**Files:**
- Create: `shared/pack_contracts/source_registry.py`
- Test: `tests/pack_contracts/test_source_registry.py`

- [ ] Implement stable source IDs from original file path plus optional sheet/page name.
- [ ] Implement collision-safe final sheet names.
- [ ] Enforce raw/source tabs last by returning an ordered registry plan.
- [ ] Add tests for two files with a `Raw Data` sheet, two CSVs with the same filename in different folders, and one PDF page source.
- [ ] Run: `python3 -m pytest tests/pack_contracts/test_source_registry.py -q`

Acceptance:

- Same source always gets the same ID in one run.
- Different sources never silently share the same final raw tab name.
- Registry exposes both human-readable names and stable IDs.

### Task 1.3: Add Structural Validators

**Files:**
- Create: `shared/pack_contracts/validation.py`
- Test: `tests/pack_contracts/test_validation.py`

- [ ] Validate every `FormulaIntent.dependencies` entry resolves to a section tab, source ID, named range, or prior formula ID.
- [ ] Validate no formula template references old standalone workbook sheet names directly.
- [ ] Validate every section has at least one tab or one blocked metric explaining why not.
- [ ] Validate source lineage references known sources.
- [ ] Validate no generated analysis tab asks for merged cells.
- [ ] Run: `python3 -m pytest tests/pack_contracts/test_validation.py -q`

Acceptance:

- Broken references fail before the workbook writer runs.
- Stale standalone sheet names are caught before LibreOffice.

### Task 1.4: Lift Unit Detection Interface

**Files:**
- Create: `shared/pack_contracts/units.py`
- Modify: `skills/customer-concentration-analysis/scripts/detect_unit.py`
- Test: `tests/pack_contracts/test_units.py`

- [ ] Move reusable verdict structure into shared code.
- [ ] Keep `detect_unit.py` CLI output compatible with its current `--json` behavior.
- [ ] Add tests for decisive ARR, decisive MRR, transactional, ambiguous, and magnitude-only tie-breaker cases.
- [ ] Run: `python3 -m pytest tests/pack_contracts/test_units.py -q`
- [ ] Run the existing customer concentration detector against one fixture or sample.

Acceptance:

- Bookings and retention can import the same `UnitVerdict`.
- Customer concentration behavior does not regress.

## Phase 2: Pilot Skill Migration With Retention

Retention is the pilot because it already has separate survey, compute, and deliver scripts and supports multi-segment outputs.

### Task 2.1: Add Retention Pack-Mode Domain Output

**Files:**
- Modify: `skills/retention-analysis/scripts/compute.py`
- Test: `tests/retention_analysis/test_pack_domain_output.py`

- [ ] Add a `--pack-domain-json <path>` option if the current JSON output is not already sufficient.
- [ ] Include metrics, period list, segment manifest, unit verdict, customer classifications, and math checks.
- [ ] Do not make workbook generation depend on this file for standalone mode unless it already does.
- [ ] Run: `python3 -m pytest tests/retention_analysis/test_pack_domain_output.py -q`

Acceptance:

- Pack mode has a fast domain math check before the final workbook exists.
- Standalone workbook behavior remains unchanged.

### Task 2.2: Add Retention Section Contract

**Files:**
- Modify: `skills/retention-analysis/scripts/deliver.py`
- Create or modify: `skills/retention-analysis/scripts/pack_section.py`
- Test: `tests/retention_analysis/test_pack_section_contract.py`

- [ ] Add a pack-mode path that emits a `SectionContract` instead of writing a standalone workbook.
- [ ] Include corkscrew tab specs, raw data requirements, helper-sheet requirements, checks, lineage, follow-ups, and blocked metrics.
- [ ] Ensure formula intent uses semantic dependencies rather than hardcoded final sheet names.
- [ ] Run: `python3 -m pytest tests/retention_analysis/test_pack_section_contract.py -q`

Acceptance:

- The retention section contract validates through `shared.pack_contracts.validation`.
- No intermediate standalone retention workbook is required for pack mode.

### Task 2.3: Prove Standalone vs Pack-Mode Parity

**Files:**
- Test: `tests/retention_analysis/test_pack_parity.py`

- [ ] Build the current standalone retention workbook for one fixture.
- [ ] Emit the pack-section contract for the same fixture.
- [ ] Compare key metrics, period labels, segment names, checks, and source lineage.
- [ ] Run: `python3 -m pytest tests/retention_analysis/test_pack_parity.py -q`

Acceptance:

- The pack contract reconciles to the standalone workbook's key outputs.
- Any mismatch is a blocker before migrating another skill.

## Phase 3: Consolidated Workpack Writer

### Task 3.1: Formula Compiler

**Files:**
- Create: `shared/workpack_writer/formulas.py`
- Test: `tests/workpack_writer/test_formula_compiler.py`

- [ ] Compile `FormulaIntent` objects after final tab names and ranges are allocated.
- [ ] Reject unknown dependencies.
- [ ] Reject templates that directly reference old standalone sheet names.
- [ ] Prefer simple formulas: direct references, `SUM`, `SUMIFS`, visible variance rows.
- [ ] Run: `python3 -m pytest tests/workpack_writer/test_formula_compiler.py -q`

Acceptance:

- Formula references are generated from the final sheet registry, not copied from intermediate workbooks.

### Task 3.2: Final Workbook Writer

**Files:**
- Create: `shared/workpack_writer/writer.py`
- Test: `tests/workpack_writer/test_writer_smoke.py`

- [ ] Write one final workbook from one or more section contracts.
- [ ] Own tab naming, tab order, formula placement, raw/source tabs last, computation tabs first, source map, follow-up list, and QA receipt.
- [ ] Do not create merged cells in generated analysis sheets.
- [ ] Preserve raw/source tabs verbatim where workbook sources are copied.
- [ ] Run: `python3 -m pytest tests/workpack_writer/test_writer_smoke.py -q`

Acceptance:

- A one-section retention workpack opens.
- The workbook contains a source map, QA receipt, retention section tabs, and raw/source tabs last.

### Task 3.3: Final QA and Recalc Copy

**Files:**
- Create: `shared/workpack_writer/qa.py`
- Test: `tests/workpack_writer/test_final_qa.py`

- [ ] Validate sheet registry before writing.
- [ ] Validate no stale standalone sheet names remain.
- [ ] Validate raw/source tabs are last.
- [ ] Validate no generated merged cells.
- [ ] Validate checks are present and structurally resolvable.
- [ ] Recalculate a throwaway copy with LibreOffice when available.
- [ ] Read cached values from the throwaway copy and confirm expected zero/100%/non-error checks.
- [ ] Ship the clean generated workbook, not a LibreOffice-mutated copy, unless a future explicit decision changes that.
- [ ] Run: `python3 -m pytest tests/workpack_writer/test_final_qa.py -q`

Acceptance:

- Broken references are caught before recalc.
- LibreOffice is used once at the final artifact level for pack mode.

## Phase 4: Controller Integration

### Task 4.1: Update Controller Skill Instructions

**Files:**
- Modify: `skills/using-investor-toolkit/SKILL.md`

- [ ] Update workflow so pack-capable specialists emit section contracts.
- [ ] Preserve fallback: specialists without pack mode still produce standalone workbooks until migrated.
- [ ] Require every input file to end as `processed`, `included as source`, `skipped`, or `blocked`.
- [ ] Require final package to preserve specialist methodology, formulas, checks, raw links, and follow-ups.
- [ ] Explicitly ban summary-only replacements of specialist outputs.

Acceptance:

- A future agent can distinguish pack-mode contracts from old workbook-copy packaging.

### Task 4.2: Add Routing Manifest Contract

**Files:**
- Create: `shared/pack_contracts/routing.py`
- Test: `tests/pack_contracts/test_routing_manifest.py`

- [ ] Track each input file's observed shape, chosen skill, evidence, status, output artifact, blockers, and source ID.
- [ ] Allow only these terminal statuses: `processed`, `included_as_source`, `skipped`, `blocked`.
- [ ] Run: `python3 -m pytest tests/pack_contracts/test_routing_manifest.py -q`

Acceptance:

- The controller cannot call a run complete while any input has no terminal status.

## Phase 5: Skill-by-Skill Migration

Migrate one skill per task group. Do not start the next migration until the current one has standalone parity, pack-section validation, and final-workpack smoke proof.

### Task 5.1: ARR-to-Bookings

**Files:**
- Modify: `skills/arr-to-bookings/scripts/arr_to_bookings.py`
- Modify or create: `skills/arr-to-bookings/scripts/pack_section.py`
- Test: `tests/arr_to_bookings/test_pack_section_contract.py`
- Test: `tests/arr_to_bookings/test_pack_parity.py`

- [ ] Split normalize, analyze, and render behavior without breaking the current CLI.
- [ ] Emit bookings section contract with formula intent and source lineage.
- [ ] Use shared unit verdicts so ARR is not annualized by mistake.
- [ ] Add standalone-vs-pack parity test.

### Task 5.2: Standardize P&L

**Files:**
- Modify: `skills/standardize-pnl/scripts/build_pnl_workbook.py`
- Create: `skills/standardize-pnl/scripts/pack_section.py`
- Test: `tests/standardize_pnl/test_pack_section_contract.py`
- Test: `tests/standardize_pnl/test_pack_parity.py`

- [ ] Preserve `Output`, `Follow-ups`, and `Source_Audit` semantics.
- [ ] Emit P&L section contract with subtotal membership, stated-vs-computed checks, source lineage, and follow-ups.
- [ ] Ensure PDF-derived source lineage is represented in the source registry.

### Task 5.3: Customer Concentration

**Files:**
- Modify: `skills/customer-concentration-analysis/scripts/build_concentration.py`
- Create: `skills/customer-concentration-analysis/scripts/pack_section.py`
- Test: `tests/customer_concentration/test_pack_section_contract.py`
- Test: `tests/customer_concentration/test_pack_parity.py`

- [ ] Preserve Top 10, remaining customers, grand total, and tie-out logic.
- [ ] Emit section contract without writing a standalone workbook in pack mode.
- [ ] Use shared `UnitVerdict`.

### Task 5.4: Pipeline Analysis

**Files:**
- Modify: `skills/pipeline-analysis/scripts/analyze_deals.py`
- Create: `skills/pipeline-analysis/scripts/pack_section.py`
- Test: `tests/pipeline_analysis/test_pack_section_contract.py`
- Test: `tests/pipeline_analysis/test_pack_parity.py`

- [ ] Split JSON summary/domain output from workbook rendering if needed.
- [ ] Emit pipeline section contract with stage/product split, weighted pipeline, target coverage, blocked metrics, and follow-ups.

## Phase 6: Enforcement After Replacements Exist

### Task 6.1: Add Import Boundary Checks

**Files:**
- Create: `importlinter.ini` or equivalent repo-native config.
- Create: `scripts/check_pack_boundaries.py`
- Test: `tests/pack_contracts/test_boundary_scanner.py`

- [ ] Enforce that shared pack contracts do not import specialist skills.
- [ ] Enforce that the workpack writer does not import domain math from specialists.
- [ ] Enforce that specialists may import shared primitives.
- [ ] Enforce that old duplicated unit verdict logic does not reappear.
- [ ] Add the boundary check to pre-commit or the repo's existing maintenance script only after all migrated code passes.

Acceptance:

- Boundaries are machine-checked after the replacement path exists.
- Do not begin with bans that block current working standalone skills.

## Final Acceptance Criteria

- Each migrated skill works in standalone mode and pack mode.
- Pack mode does not create or verify intermediate standalone workbooks for migrated skills.
- Final workpack is written once from validated section contracts.
- Domain math checks run before packaging.
- LibreOffice recalc happens once at the final artifact level, preferably on a throwaway copy.
- Broken references are caught before recalc by sheet-registry validation.
- Retention and bookings support multi-segment inputs natively.
- The pack accepts messy Excel, CSV/TSV, PDF, Salesforce-style exports, multi-sheet files, and multi-file folders.
- Unit handling is shared across skills.
- Final workpacks follow finance formatting rules.
- Computation tabs come first; raw/source tabs come last.
- No merged cells are created by generated analysis sheets.
- Every input file has a terminal routing status.
- Existing standalone fixtures and self-tests continue passing.
- Golden parity tests prove pack-section contracts reconcile to standalone specialist outputs.
- The final package preserves specialist tabs, formulas, checks, source lineage, follow-ups, and blocked metrics instead of replacing them with summary-only tabs.

## Suggested Execution Order For Next Session

1. Run Phase 0 and save baseline notes.
2. Implement Phase 1 shared primitives.
3. Pilot Phase 2 with retention only.
4. Build Phase 3 final writer around the retention section contract.
5. Update controller instructions in Phase 4.
6. Migrate remaining skills one at a time in Phase 5.
7. Add enforcement only after migration paths pass.

## First Commit Boundary

The first commit should include only:

- `shared/pack_contracts/__init__.py`
- `shared/pack_contracts/models.py`
- `tests/pack_contracts/test_models.py`
- minimal package import smoke test

Commit message:

```bash
git commit -m "feat: add investor toolkit pack contract primitives"
```

Do not include controller rewrites, workpack writer code, or skill migrations in the first commit.
