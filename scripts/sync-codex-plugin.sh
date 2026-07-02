#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PLUGIN_NAME="investor-toolkit"
MARKETPLACE_NAME="investor-toolkit-local"
MARKETPLACE_ROOT="$REPO_ROOT"

python3 -m json.tool "$REPO_ROOT/.codex-plugin/plugin.json" >/dev/null
python3 -m json.tool "$REPO_ROOT/.agents/plugins/marketplace.json" >/dev/null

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

codex plugin marketplace add "$MARKETPLACE_ROOT" || true
codex plugin add "${PLUGIN_NAME}@${MARKETPLACE_NAME}"

echo "Done. Start a new Codex thread to pick up updated plugin skills."
