#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$REPO_ROOT"

python3 -m py_compile \
  skills/arr-to-bookings/scripts/arr_to_bookings.py \
  skills/arr-to-bookings/scripts/normalize.py \
  skills/customer-concentration-analysis/scripts/build_concentration.py \
  skills/customer-concentration-analysis/scripts/detect_unit.py \
  skills/excel-to-jsonl/scripts/excel_to_jsonl.py \
  skills/pipeline-analysis/scripts/analyze_deals.py \
  skills/render-market-map/scripts/render_market_map.py \
  skills/retention-analysis/scripts/compute.py \
  skills/retention-analysis/scripts/deliver.py \
  skills/retention-analysis/scripts/survey.py \
  skills/standardize-pnl/scripts/build_pnl_workbook.py \
  skills/standardize-pnl/scripts/verify_workbook.py

# --help proves the CLI entrypoint parses args cleanly. Only run it on scripts
# that actually support --help. build_pnl_workbook.py and verify_workbook.py
# take bare positional sys.argv (no argparse) and EXIT NON-ZERO on --help, which
# would abort this whole script under `set -euo pipefail`. They are load-checked
# by the py_compile step above; do not add --help runs for them.
python3 skills/arr-to-bookings/scripts/arr_to_bookings.py --help >/dev/null
python3 skills/arr-to-bookings/scripts/normalize.py --help >/dev/null
python3 skills/customer-concentration-analysis/scripts/build_concentration.py --help >/dev/null
python3 skills/customer-concentration-analysis/scripts/detect_unit.py --help >/dev/null
python3 skills/excel-to-jsonl/scripts/excel_to_jsonl.py --help >/dev/null
python3 skills/pipeline-analysis/scripts/analyze_deals.py --help >/dev/null
python3 skills/render-market-map/scripts/render_market_map.py --help >/dev/null
python3 skills/retention-analysis/scripts/compute.py --help >/dev/null
python3 skills/retention-analysis/scripts/deliver.py --help >/dev/null
python3 skills/retention-analysis/scripts/survey.py --help >/dev/null

echo "Phase 0 import smoke passed."
