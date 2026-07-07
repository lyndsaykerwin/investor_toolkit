#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SOURCE_SKILLS="$REPO_ROOT/skills"
PLUGIN_SKILLS="$REPO_ROOT/plugins/investor-toolkit/skills"

if [[ ! -d "$SOURCE_SKILLS" ]]; then
  echo "Missing source skills directory: $SOURCE_SKILLS" >&2
  exit 1
fi

rm -rf "$PLUGIN_SKILLS"
mkdir -p "$PLUGIN_SKILLS"
rsync -a \
  --exclude '.DS_Store' \
  --exclude '.pytest_cache' \
  "$SOURCE_SKILLS/" "$PLUGIN_SKILLS/"

echo "Synced Claude plugin skills: $PLUGIN_SKILLS"
