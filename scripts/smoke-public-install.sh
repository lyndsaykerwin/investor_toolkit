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

if [[ "$missing" -ne 0 ]]; then
  echo "FAIL one or more skills are missing SKILL.md content."
  exit 1
fi

echo "Public install smoke passed."
