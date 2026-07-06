#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import shutil
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.utils import column_index_from_string, get_column_letter

from customer_revenue_long import validate_csv


def _period(value) -> str:
    if isinstance(value, dt.datetime):
        value = value.date()
    if isinstance(value, dt.date):
        return f"{value.year:04d}-{value.month:02d}"
    text = str(value).strip()
    for fmt in (
        "%Y-%m",
        "%Y-%m-%d",
        "%Y-%m-%d %H:%M:%S",
        "%m/%d/%Y",
        "%m/%d/%y",
        "%b-%y",
        "%b-%Y",
        "%b %Y",
        "%B %Y",
    ):
        try:
            parsed = dt.datetime.strptime(text, fmt)
            return f"{parsed.year:04d}-{parsed.month:02d}"
        except ValueError:
            continue
    raise ValueError(f"cannot parse period header {value!r}")


def _num(value) -> float:
    if value in (None, ""):
        return 0.0
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip().replace("$", "").replace(",", "")
    if text.startswith("(") and text.endswith(")"):
        text = "-" + text[1:-1]
    return float(text)


def _write_report(report_json: str | None, report: dict) -> None:
    if report_json:
        Path(report_json).parent.mkdir(parents=True, exist_ok=True)
        Path(report_json).write_text(json.dumps(report, indent=2), encoding="utf-8")


def _copy_canonical_csv(source_path: str, output_csv: str, report_json: str | None = None) -> dict:
    data = validate_csv(source_path)
    Path(output_csv).parent.mkdir(parents=True, exist_ok=True)
    if Path(source_path).resolve() != Path(output_csv).resolve():
        shutil.copyfile(source_path, output_csv)
    report = {
        "source_file": str(Path(source_path).resolve()),
        "source_format": "canonical_csv",
        "unit": data.unit,
        "period_count": len({row.period for row in data.rows}),
        "rows_written": len(data.rows),
        "output_csv": str(Path(output_csv).resolve()),
        "trace_map": {},
    }
    _write_report(report_json, report)
    return report


def normalize_to_csv(
    source_path: str,
    output_csv: str,
    report_json: str | None = None,
    sheet: str | None = None,
    customer_col: str = "A",
    header_row: int = 1,
    first_data_row: int = 2,
    last_data_row: int | None = None,
    first_date_col: str = "B",
    actuals_through: str | None = None,
    unit: str = "MRR",
) -> dict:
    suffix = Path(source_path).suffix.lower()
    if suffix == ".csv":
        return _copy_canonical_csv(source_path, output_csv, report_json)

    wb = load_workbook(source_path, data_only=True, read_only=False)
    ws = wb[sheet] if sheet else wb[wb.sheetnames[0]]
    customer_idx = column_index_from_string(customer_col)
    first_date_idx = column_index_from_string(first_date_col)
    cutoff = _period(actuals_through) if actuals_through else None
    last_row = last_data_row or ws.max_row

    periods: list[tuple[int, str]] = []
    col_idx = first_date_idx
    while ws.cell(header_row, col_idx).value not in (None, ""):
        period = _period(ws.cell(header_row, col_idx).value)
        if cutoff and period > cutoff:
            break
        periods.append((col_idx, period))
        col_idx += 1

    Path(output_csv).parent.mkdir(parents=True, exist_ok=True)
    rows_written = 0
    trace_map: dict[str, str] = {}
    with open(output_csv, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(
            fh,
            fieldnames=["customer_id", "period", "amount", "unit", "source_ref"],
        )
        writer.writeheader()
        for row_idx in range(first_data_row, last_row + 1):
            customer = ws.cell(row_idx, customer_idx).value
            if customer in (None, ""):
                continue
            customer_id = str(customer).strip()
            for col_idx, period in periods:
                source_ref = f"{ws.title}!{get_column_letter(col_idx)}{row_idx}"
                writer.writerow(
                    {
                        "customer_id": customer_id,
                        "period": period,
                        "amount": _num(ws.cell(row_idx, col_idx).value),
                        "unit": unit,
                        "source_ref": source_ref,
                    }
                )
                trace_map[f"{customer_id}|{period}"] = source_ref
                rows_written += 1

    report = {
        "source_file": str(Path(source_path).resolve()),
        "source_format": "workbook_wide",
        "source_sheet": ws.title,
        "customer_col": customer_col,
        "header_row": header_row,
        "first_data_row": first_data_row,
        "last_data_row": last_row,
        "first_date_col": first_date_col,
        "actuals_through": cutoff,
        "unit": unit,
        "period_count": len(periods),
        "rows_written": rows_written,
        "output_csv": str(Path(output_csv).resolve()),
        "trace_map": trace_map,
    }
    _write_report(report_json, report)
    return report


def _load_config(path: str | None) -> dict:
    if not path or not Path(path).exists():
        return {}
    with open(path, "r", encoding="utf-8") as fh:
        cfg = json.load(fh)
    return {
        "sheet": cfg.get("source_sheet") or cfg.get("sheet"),
        "customer_col": cfg.get("source_customer_col") or cfg.get("customer_col"),
        "header_row": cfg.get("source_header_row") or cfg.get("header_row"),
        "first_data_row": cfg.get("source_first_data_row") or cfg.get("first_data_row"),
        "last_data_row": cfg.get("source_last_data_row") or cfg.get("last_data_row"),
        "first_date_col": cfg.get("source_first_date_col") or cfg.get("first_date_col"),
        "actuals_through": cfg.get("actuals_through"),
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Normalize retention source data to customer_revenue_long_v1 CSV.")
    parser.add_argument("--source", dest="source_path", required=True)
    parser.add_argument("--out", dest="output_csv", required=True)
    parser.add_argument("--report-json", default=None)
    parser.add_argument("--config", default=None)
    parser.add_argument("--sheet", default=None)
    parser.add_argument("--customer-col", default="A")
    parser.add_argument("--header-row", type=int, default=1)
    parser.add_argument("--first-data-row", type=int, default=2)
    parser.add_argument("--last-data-row", type=int, default=None)
    parser.add_argument("--first-date-col", default="B")
    parser.add_argument("--actuals-through", default=None)
    parser.add_argument("--unit", choices=["MRR", "ARR"], default="MRR")
    args = parser.parse_args(argv)

    values = vars(args)
    cfg = _load_config(values.pop("config"))
    defaults = {
        "sheet": None,
        "customer_col": "A",
        "header_row": 1,
        "first_data_row": 2,
        "last_data_row": None,
        "first_date_col": "B",
        "actuals_through": None,
    }
    for key, value in cfg.items():
        if value is not None and values.get(key) == defaults.get(key):
            values[key] = value

    report = normalize_to_csv(**values)
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
