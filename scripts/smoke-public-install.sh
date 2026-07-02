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

lyndsay_path_pattern="/Users/${LYNDSAY_LOCAL_USER:-lyndsay}"
if rg -n "$lyndsay_path_pattern" README.md skills scripts .codex-plugin .claude-plugin .agents; then
  echo "FAIL public files contain Lyndsay-specific absolute paths."
  exit 1
fi

if [[ ! -f SCHEMA_CONVENTIONS.md ]]; then
  echo "FAIL schema convention doc missing: SCHEMA_CONVENTIONS.md"
  exit 1
fi
for required in \
  "source_file" \
  "source_files" \
  "blocked_metrics" \
  "follow_up_requests" \
  "included_as_source"
do
  if ! rg -n "$required" SCHEMA_CONVENTIONS.md >/dev/null; then
    echo "FAIL schema convention missing required term: $required"
    exit 1
  fi
done

if [[ "$missing" -ne 0 ]]; then
  echo "FAIL one or more skills are missing SKILL.md content."
  exit 1
fi

scripts/smoke-phase0-imports.sh

echo "Public install smoke passed."
