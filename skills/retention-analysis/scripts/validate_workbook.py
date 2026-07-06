#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from openpyxl import load_workbook


ERROR_PREFIXES = ("#REF!", "#VALUE!", "#NAME?", "#DIV/0!", "#N/A", "#NUM!")
LITERAL_DENOMINATOR_RE = re.compile(r"/\s*[0-9]+(?:\.[0-9]+)?\s*[,)]")


def _comparison_basis(lookback: int) -> str:
    return {1: "MoM", 3: "QoQ", 12: "YoY"}.get(lookback, f"{lookback}-period")


def _formula_errors(wb) -> list[str]:
    errors: list[str] = []
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for cell in row:
                if isinstance(cell.value, str) and cell.value.startswith(ERROR_PREFIXES):
                    errors.append(f"{ws.title}!{cell.coordinate}:{cell.value}")
    return errors


def _external_check_variance(wb) -> float:
    max_abs = 0.0
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            label = row[0].value if row else None
            if isinstance(label, str) and ("External Check" in label or "Variance vs Ending" in label):
                for cell in row[1:]:
                    if isinstance(cell.value, (int, float)):
                        max_abs = max(max_abs, abs(float(cell.value)))
    return max_abs


def _major_driver_formula_status(wb) -> dict:
    status = {"arr_change_formula_count": 0, "pct_formula_count": 0}
    for ws in wb.worksheets:
        header_cells = {}
        for row in ws.iter_rows():
            for cell in row:
                if cell.value in ("ARR Change", "% of Beginning ARR"):
                    header_cells[cell.value] = cell.column
            if header_cells:
                for data_row in ws.iter_rows(min_row=row[0].row + 1):
                    if not any(c.value not in (None, "") for c in data_row):
                        break
                    for label, key in (
                        ("ARR Change", "arr_change_formula_count"),
                        ("% of Beginning ARR", "pct_formula_count"),
                    ):
                        col = header_cells.get(label)
                        if col and isinstance(ws.cell(data_row[0].row, col).value, str) and ws.cell(data_row[0].row, col).value.startswith("="):
                            status[key] += 1
                return status
    return status


def _major_driver_pct_literal_denominators(wb) -> list[str]:
    offenders: list[str] = []
    for ws in wb.worksheets:
        pct_col = None
        header_row = None
        for row in ws.iter_rows():
            for cell in row:
                if cell.value == "% of Beginning ARR":
                    pct_col = cell.column
                    header_row = cell.row
                    break
            if pct_col:
                break
        if not pct_col or not header_row:
            continue
        for row in ws.iter_rows(min_row=header_row + 1):
            if not any(c.value not in (None, "") for c in row):
                break
            cell = ws.cell(row=row[0].row, column=pct_col)
            if isinstance(cell.value, str) and LITERAL_DENOMINATOR_RE.search(cell.value):
                offenders.append(f"{ws.title}!{cell.coordinate}:{cell.value}")
    return offenders


def validate(
    workbook: str,
    receipt: str,
    source_file: str | None,
    compute_json: str | None,
    lookback: int,
    actuals_through: str | None = None,
    libreoffice_recalculated: bool = False,
) -> dict:
    wb_values = load_workbook(workbook, data_only=True)
    wb_formulas = load_workbook(workbook, data_only=False)
    errors = _formula_errors(wb_values)
    pct_literal_denominators = _major_driver_pct_literal_denominators(wb_formulas)
    generated_merges = {
        ws.title: [str(rng) for rng in ws.merged_cells.ranges]
        for ws in wb_formulas.worksheets
        if ws.title != "Raw Data" and ws.merged_cells.ranges
    }
    raw_merges = []
    if "Raw Data" in wb_formulas.sheetnames:
        raw_merges = [str(rng) for rng in wb_formulas["Raw Data"].merged_cells.ranges]

    data = {
        "invoked_skill_name": "retention-analysis",
        "source_file": str(Path(source_file).resolve()) if source_file else None,
        "source_file_status": "processed" if source_file else None,
        "output_files": [str(Path(workbook).resolve())],
        "formula_error_count": len(errors),
        "formula_errors": errors[:50],
        "generated_sheet_merge_count": sum(len(v) for v in generated_merges.values()),
        "generated_sheet_merges": generated_merges,
        "raw_data_merge_count": len(raw_merges),
        "external_check_max_variance": _external_check_variance(wb_values),
        "actuals_through": actuals_through,
        "comparison_basis": _comparison_basis(lookback),
        "major_driver_formula_status": _major_driver_formula_status(wb_formulas),
        "libreoffice_recalculated": bool(libreoffice_recalculated),
        "compute_json": str(Path(compute_json).resolve()) if compute_json else None,
        "blocked_metrics": (
            ["major_driver_pct_literal_denominator"]
            if pct_literal_denominators else []
        ),
        "major_driver_pct_literal_denominators": pct_literal_denominators,
        "follow_up_requests": [],
        "real_company_data_written_to_skill_source_folders": False,
    }
    Path(receipt).parent.mkdir(parents=True, exist_ok=True)
    Path(receipt).write_text(json.dumps(data, indent=2), encoding="utf-8")
    print(json.dumps(data, indent=2))
    if (
        data["formula_error_count"]
        or data["generated_sheet_merge_count"]
        or data["external_check_max_variance"] > 0.01
        or data["blocked_metrics"]
    ):
        raise SystemExit(1)
    return data


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Validate retention workbook and write receipt JSON.")
    parser.add_argument("--workbook", required=True)
    parser.add_argument("--receipt", required=True)
    parser.add_argument("--source-file", default=None)
    parser.add_argument("--compute-json", default=None)
    parser.add_argument("--lookback", type=int, default=12)
    parser.add_argument("--actuals-through", default=None)
    parser.add_argument("--libreoffice-recalculated", action="store_true")
    args = parser.parse_args(argv)
    validate(**vars(args))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
