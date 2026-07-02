# Investor Toolkit V1 Public Standalone Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ship Investor Toolkit v1 as a public, installable standalone skill bundle with a thin orchestrator that routes files to existing specialist skills and preserves their outputs.

**Architecture:** Do not build pack mode, consolidated workbook contracts, or a final workpack writer. Keep specialist skills self-contained and standalone. Update install docs, link checks, and `using-investor-toolkit` so a new user can clone the repo, expose the skills, run the existing specialist workflows, and receive a manifest/QA receipt instead of one stitched workbook.

**Tech Stack:** Bash, Markdown, existing Python skill scripts, Claude/Codex skill folders, JSON plugin manifests, optional pytest or shell-based smoke checks.

---

## Scope Boundary

This plan intentionally removes the consolidated-pack objective from v1.

Do not create:

- `shared/pack_contracts/`
- `shared/workpack_writer/`
- `src/investor_toolkit/pack_contracts/`
- `src/investor_toolkit/workpack_writer/`
- pack-mode section contracts
- a final workbook writer
- cross-workbook formula stitching
- shared schema migrations

Do update:

- public install documentation;
- link verification;
- controller/orchestrator instructions;
- lightweight public smoke checks;
- v1 docs that explain the product boundary.

## Current Files And Responsibilities

- `README.md` - public install and repo overview. Must not require Lyndsay-specific paths for the main install flow.
- `scripts/link-skills.sh` - links every skill folder into local Claude/Codex discovery roots.
- `scripts/check-links.sh` - verifies every intended skill is linked correctly.
- `scripts/sync-codex-plugin.sh` - syncs the local Codex plugin cache. It should be portable enough to live in a public repo: validate JSON everywhere, use optional helper validation only when the helper exists, and avoid hard-coded user paths.
- `.codex-plugin/plugin.json` - Codex plugin manifest.
- `.claude-plugin/plugin.json` - Claude plugin manifest.
- `.agents/plugins/marketplace.json` - local/plugin marketplace manifest.
- `skills/using-investor-toolkit/SKILL.md` - controller skill. Must become a router that preserves standalone outputs.
- `skills/*/SKILL.md` - specialist skill instructions. Should continue to work standalone.
- `docs/superpowers/plans/2026-07-01-investor-toolkit-v1-standalone-public-cto-plan.md` - CTO/product plan for this v1 direction.

## Task 1: Make The V1 Boundary Explicit In Docs

**Files:**
- Modify: `README.md`
- Read: `docs/superpowers/plans/2026-07-01-investor-toolkit-v1-standalone-public-cto-plan.md`

- [ ] **Step 1: Update README install path to be public-first**

Replace the local-only clone example:

```bash
git clone https://github.com/lyndsaykerwin/investor-toolkit.git /Users/lyndsay/Documents/Agent_Skills/investor-toolkit
cd /Users/lyndsay/Documents/Agent_Skills/investor-toolkit
scripts/link-skills.sh
scripts/check-links.sh
```

with:

```bash
git clone https://github.com/lyndsaykerwin/investor-toolkit.git
cd investor-toolkit
scripts/link-skills.sh
scripts/check-links.sh
```

- [ ] **Step 2: Add an optional custom-location note**

Add this below the public install command:

```markdown
You can clone the repo anywhere. The scripts resolve paths relative to the repo root. If your Claude or Codex skill directories are not the defaults, set `CLAUDE_SKILLS_DIR` or `CODEX_SKILLS_DIR` before running `scripts/link-skills.sh`.
```

- [ ] **Step 3: Clarify v1 output shape**

Add this to the "What's Inside" or a new "V1 Workflow" section:

```markdown
**V1 output model:** each analytics skill produces its own standalone deliverable. `using-investor-toolkit` is a router/controller that inventories a file dump, runs the relevant specialist skills, and records what was processed, skipped, or blocked. It does not merge specialist workbooks into one consolidated workbook in v1.
```

- [ ] **Step 4: Run a docs grep**

Run:

```bash
rg -n "/Users/lyndsay|consolidated workpack|one final workbook|pack mode|pack-mode" README.md skills docs .codex-plugin .claude-plugin .agents
```

Expected:

- No `/Users/lyndsay` matches in public install docs.
- Any remaining `consolidated workpack`, `one final workbook`, or `pack mode` matches are either in superseded planning docs or clearly marked as v2/future.

- [ ] **Step 5: Commit**

```bash
git add README.md
git commit -m "docs: clarify public standalone v1 workflow"
```

## Task 2: Update The Controller Skill To Route, Not Pack

**Files:**
- Modify: `skills/using-investor-toolkit/SKILL.md`

- [ ] **Step 1: Replace the front matter description**

Use:

```markdown
description: Use when routing investor file dumps to the right standalone Investor Toolkit skills with manifest, QA, and follow-up tracking.
```

- [ ] **Step 2: Replace Role**

Replace the current Role section with:

```markdown
## Role
You are the controller. Inventory the input files, identify what data is present, route each file to the relevant standalone Investor Toolkit specialist skill, preserve that specialist's output, and record what happened.
```

- [ ] **Step 3: Replace Non-Negotiable**

Use:

```markdown
## Non-Negotiable
If a specialist applies, invoke it as-is and follow its workflow exactly. Preserve its methodology, formulas, checks, acceptance criteria, and standalone output files. Do not manually recreate analysis unless the specialist is blocked; record the blocker.

V1 does not produce one consolidated workbook. Do not stitch sheets together, rewrite formulas across workbooks, create a shared front sheet, or flatten specialist outputs into summary tabs. Return a folder of standalone specialist artifacts plus manifest/QA notes.
```

- [ ] **Step 4: Keep Routing, but normalize status language**

Keep the existing routing bullets, but use `arr-to-bookings` rather than `ARR-to-bookings` to match the folder name.

- [ ] **Step 5: Replace Workbook Contract with Output Contract**

Use:

```markdown
## Output Contract
Produce standalone specialist outputs unless the user explicitly asks for a different shape. The default output package is a folder containing:

- each specialist's original deliverable files;
- `ROUTING_MANIFEST.md`;
- `QA_RECEIPT.md`;
- `FOLLOW_UP_REQUESTS.md` when questions or missing inputs remain.

Do not create a consolidated workbook in v1. If the user asks for one workbook, explain that v1 returns separate verified specialist outputs and ask whether they want a manual packaging pass as a custom follow-up.
```

- [ ] **Step 6: Replace Workflow**

Use:

```markdown
## Workflow
1. Inventory each file: type, sheets/pages, header row, date grain, formulas, hidden/model tabs, partial periods, raw/transformed status, and likely domain.
2. Build a routing manifest: file, evidence, chosen skill, status, output path, and blocker if any.
3. Invoke each matching specialist and follow its workflow exactly.
4. Save each specialist's standalone artifacts in the requested output folder or the company's `Analysis/` folder when using the founder-pack layout.
5. Add `ROUTING_MANIFEST.md`, `QA_RECEIPT.md`, and `FOLLOW_UP_REQUESTS.md` if needed.
```

- [ ] **Step 7: Replace Completion Criteria**

Use:

```markdown
## Completion Criteria
Every input file is marked `processed`, `included_as_source`, `skipped`, or `blocked`.

QA must confirm: each invoked specialist completed its own acceptance criteria, output files exist, workbook outputs open when applicable, skipped files have reasons, blocked files have explicit missing input or user questions, and no real company data was written into skill source folders.
```

- [ ] **Step 8: Verify no pack language remains in controller**

Run:

```bash
rg -n "consolidated|one final|stitch|pack mode|pack-mode|front-sheet|combine specialist" skills/using-investor-toolkit/SKILL.md
```

Expected:

- No match, except `Do not create a consolidated workbook in v1` and similar explicit out-of-scope language.

- [ ] **Step 9: Commit**

```bash
git add skills/using-investor-toolkit/SKILL.md
git commit -m "fix: make investor toolkit controller route standalone skills"
```

## Task 3: Fix Skill Link Discovery For `using-investor-toolkit`

**Files:**
- Modify: `scripts/check-links.sh`
- Verify: `scripts/link-skills.sh`

- [ ] **Step 1: Add `using-investor-toolkit` to the static check list**

In `scripts/check-links.sh`, add:

```bash
  using-investor-toolkit
```

to the `SKILLS=(...)` array.

- [ ] **Step 2: Verify `link-skills.sh` already discovers it dynamically**

Run:

```bash
scripts/link-skills.sh
```

Expected output includes:

```text
Linked .../using-investor-toolkit -> .../skills/using-investor-toolkit
```

- [ ] **Step 3: Run link check**

Run:

```bash
scripts/check-links.sh
```

Expected output includes:

```text
OK .../using-investor-toolkit -> .../skills/using-investor-toolkit
All investor-toolkit skill links are healthy.
```

- [ ] **Step 4: Commit**

```bash
git add scripts/check-links.sh
git commit -m "fix: verify using-investor-toolkit skill links"
```

## Task 4: Make Codex Plugin Sync Portable

**Files:**
- Modify: `scripts/sync-codex-plugin.sh`

- [ ] **Step 1: Replace hard-coded validator path with optional discovery**

Replace the current helper-validation block with:

```bash
VALIDATOR="${CODEX_PLUGIN_VALIDATOR:-$HOME/.codex/skills/.system/plugin-creator/scripts/validate_plugin.py}"
CACHEBUSTER="${CODEX_PLUGIN_CACHEBUSTER:-$HOME/.codex/skills/.system/plugin-creator/scripts/update_plugin_cachebuster.py}"

if [[ -f "$VALIDATOR" && -f "$CACHEBUSTER" ]]; then
  if python3 - <<'PY'
try:
    import yaml  # noqa: F401
except Exception:
    raise SystemExit(1)
PY
  then
    python3 "$VALIDATOR" "$REPO_ROOT"
    python3 "$CACHEBUSTER" "$REPO_ROOT"
  else
    echo "PyYAML is not installed, so skipping Codex plugin helper validation/cachebuster."
    echo "JSON manifests are valid; continuing with marketplace/plugin install."
  fi
else
  echo "Codex plugin helper scripts not found; skipping optional helper validation/cachebuster."
  echo "Set CODEX_PLUGIN_VALIDATOR and CODEX_PLUGIN_CACHEBUSTER to enable them."
fi
```

- [ ] **Step 2: Verify there are no Lyndsay-specific absolute paths**

Run:

```bash
rg -n "/Users/lyndsay" scripts/sync-codex-plugin.sh
```

Expected:

- No matches.

- [ ] **Step 3: Verify JSON manifest validation still runs**

Run:

```bash
bash -n scripts/sync-codex-plugin.sh
python3 -m json.tool .codex-plugin/plugin.json >/dev/null
python3 -m json.tool .agents/plugins/marketplace.json >/dev/null
```

Expected:

- All commands exit 0.

- [ ] **Step 4: Commit**

```bash
git add scripts/sync-codex-plugin.sh
git commit -m "fix: make codex plugin sync script portable"
```

## Task 5: Add Public Smoke Checks

**Files:**
- Create: `scripts/smoke-public-install.sh`
- Modify: `README.md`

- [ ] **Step 1: Create the smoke script**

Create `scripts/smoke-public-install.sh`:

```bash
#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$REPO_ROOT"

python3 -m json.tool .codex-plugin/plugin.json >/dev/null
python3 -m json.tool .claude-plugin/plugin.json >/dev/null
python3 -m json.tool .agents/plugins/marketplace.json >/dev/null

missing=0
for skill_md in skills/*/SKILL.md; do
  skill_dir="$(dirname "$skill_md")"
  skill_name="$(basename "$skill_dir")"
  if [[ ! -s "$skill_md" ]]; then
    echo "FAIL empty SKILL.md: $skill_md"
    missing=1
  else
    echo "OK skill: $skill_name"
  fi
done

if rg -n "/Users/lyndsay" README.md skills scripts .codex-plugin .claude-plugin .agents; then
  echo "FAIL public files contain Lyndsay-specific absolute paths."
  exit 1
fi

if [[ "$missing" -ne 0 ]]; then
  echo "FAIL one or more skills are missing SKILL.md content."
  exit 1
fi

echo "Public install smoke passed."
```

- [ ] **Step 2: Make it executable**

Run:

```bash
chmod +x scripts/smoke-public-install.sh
```

- [ ] **Step 3: Add README verification command**

Add:

````markdown
Optional public-repo smoke check:

```bash
scripts/smoke-public-install.sh
```
````

- [ ] **Step 4: Run smoke**

Run:

```bash
scripts/smoke-public-install.sh
```

Expected:

```text
Public install smoke passed.
```

- [ ] **Step 5: Commit**

```bash
git add scripts/smoke-public-install.sh README.md
git commit -m "test: add public install smoke check"
```

## Task 6: Mark Pack-Mode Plan As Superseded

**Files:**
- Modify: `docs/superpowers/plans/2026-07-01-investor-toolkit-pack-mode-execution-graph.md`

- [ ] **Step 1: Add supersession notice at the top**

Insert after the title:

```markdown
> **Superseded for v1:** Do not execute this pack-mode plan for the initial public release. V1 ships standalone specialist skills plus a thin router. Revisit consolidated pack mode only after usage shows firms repeatedly need one combined workbook. See `docs/superpowers/plans/2026-07-01-investor-toolkit-v1-standalone-public-cto-plan.md` and `docs/superpowers/plans/2026-07-01-investor-toolkit-v1-public-standalone-implementation.md`.
```

- [ ] **Step 2: Run a grep to confirm the new plan is discoverable**

Run:

```bash
rg -n "Superseded for v1|standalone specialist skills|thin router" docs/superpowers/plans
```

Expected:

- Matches in the old pack-mode plan and the new v1 plans.

- [ ] **Step 3: Commit**

```bash
git add docs/superpowers/plans
git commit -m "docs: supersede pack mode with standalone v1 plan"
```

## Task 7: Final Verification

**Files:**
- Verify: all touched docs/scripts/skills

- [ ] **Step 1: Check git status**

Run:

```bash
git status --short
```

Expected:

- Only intentional files remain changed before commit, or clean after final commit.

- [ ] **Step 2: Run link flow**

Run:

```bash
scripts/link-skills.sh
scripts/check-links.sh
```

Expected:

- All intended skill links are healthy, including `using-investor-toolkit`.

- [ ] **Step 3: Run public smoke**

Run:

```bash
scripts/smoke-public-install.sh
```

Expected:

```text
Public install smoke passed.
```

- [ ] **Step 4: Confirm no v1 docs promise consolidated workbook**

Run:

```bash
rg -n "one final workbook|consolidated workbook|consolidated workpack|pack mode|pack-mode" README.md skills/using-investor-toolkit/SKILL.md docs/superpowers/plans/2026-07-01-investor-toolkit-v1-standalone-public-cto-plan.md docs/superpowers/plans/2026-07-01-investor-toolkit-v1-public-standalone-implementation.md
```

Expected:

- Matches only describe those items as out of scope or future v2.

## First Commit Boundary

The first implementation commit should be only the controller wording change if `skills/using-investor-toolkit/SKILL.md` is already tracked. If it is still untracked, commit the skill itself first before editing other files.

Suggested sequence:

```bash
git add skills/using-investor-toolkit/SKILL.md
git commit -m "feat: add investor toolkit controller skill"
```

Then continue with Task 2 edits.

## Handoff Notes

- There is existing uncommitted work in this repo as of plan creation: `scripts/link-skills.sh`, `docs/`, and `skills/using-investor-toolkit/`.
- Do not overwrite unrelated local changes.
- Treat `scripts/sync-codex-plugin.sh` as optional for public users; the primary public path is `scripts/link-skills.sh && scripts/check-links.sh`.
- The deliverable for v1 is a clean public standalone toolkit, not a consolidated workbook engine.
