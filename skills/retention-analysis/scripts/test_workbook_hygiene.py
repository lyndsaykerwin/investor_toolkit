import csv
import datetime as dt
from pathlib import Path

from openpyxl import Workbook, load_workbook

import deliver


MONTHS = [f"2025-{month:02d}" for month in range(1, 13)] + ["2026-01"]


def write_csv(path: Path, rows):
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["customer_id", "period", "amount", "unit"])
        writer.writeheader()
        writer.writerows(rows)


def test_generated_sheets_have_no_merges_but_raw_data_preserves_source_merges(tmp_path):
    src = tmp_path / "source.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.title = "Source"
    ws["A1"] = "Merged source title"
    ws.merge_cells("A1:C1")
    ws["A2"] = "Customer"
    for idx in range(13):
        ws.cell(row=2, column=2 + idx, value=dt.date(2025, 1, 1) + dt.timedelta(days=31 * idx))
    ws["A3"] = "A"
    for idx in range(13):
        ws.cell(row=3, column=2 + idx, value=100)
    wb.save(src)

    csv_path = tmp_path / "long.csv"
    write_csv(
        csv_path,
        [
            {"customer_id": "A", "period": period, "amount": "100", "unit": "MRR"}
            for period in MONTHS
        ],
    )
    out = tmp_path / "out.xlsx"

    deliver.deliver(
        str(csv_path),
        str(out),
        arr_factor=None,
        source_path=str(src),
        source_sheet="Source",
        source_customer_col="A",
        source_first_data_row=3,
        source_first_date_col="B",
        source_header_row=2,
        source_last_data_row=3,
        lookback=12,
    )

    result = load_workbook(out, data_only=False)
    assert list(result["Raw Data"].merged_cells.ranges)
    deliver.assert_no_generated_merges(result)
    assert not list(result["Corkscrew"].merged_cells.ranges)
    assert not list(result["Raw Data with Analysis"].merged_cells.ranges)


def test_generated_merge_assertion_fails_on_model_sheet():
    wb = Workbook()
    wb.active.title = "Corkscrew"
    wb["Corkscrew"].merge_cells("A1:B1")

    try:
        deliver.assert_no_generated_merges(wb)
    except ValueError as exc:
        assert "Corkscrew" in str(exc)
    else:
        raise AssertionError("expected generated merge assertion to fail")
