import datetime as dt
import json
from pathlib import Path

from openpyxl import Workbook

import customer_revenue_long as crl
import source_normalize


def make_wide_workbook(path: Path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Raw Data"
    ws["B11"] = "Customer"
    ws["G11"] = dt.date(2025, 1, 31)
    ws["H11"] = dt.date(2025, 2, 28)
    ws["B12"] = "A"
    ws["G12"] = 100
    ws["H12"] = 150
    ws["B13"] = "B"
    ws["G13"] = 0
    ws["H13"] = 200
    wb.save(path)


def test_wide_workbook_normalizes_to_canonical_csv(tmp_path):
    src = tmp_path / "source.xlsx"
    out = tmp_path / "long.csv"
    report = tmp_path / "shape.json"
    make_wide_workbook(src)

    source_normalize.normalize_to_csv(
        source_path=str(src),
        output_csv=str(out),
        report_json=str(report),
        sheet="Raw Data",
        customer_col="B",
        header_row=11,
        first_data_row=12,
        last_data_row=13,
        first_date_col="G",
        actuals_through="2025-02",
        unit="MRR",
    )

    data = crl.validate_csv(str(out))
    assert data.unit == "MRR"
    assert len(data.rows) == 4
    assert {(r.customer_id, r.period, r.amount) for r in data.rows} == {
        ("A", "2025-01", 100.0),
        ("A", "2025-02", 150.0),
        ("B", "2025-01", 0.0),
        ("B", "2025-02", 200.0),
    }
    shape = json.loads(report.read_text(encoding="utf-8"))
    assert shape["source_file"].endswith("source.xlsx")
    assert shape["rows_written"] == 4


def test_canonical_csv_source_is_copied_and_reported(tmp_path):
    src = tmp_path / "canonical.csv"
    out = tmp_path / "normalized.csv"
    report = tmp_path / "shape.json"
    src.write_text(
        "customer_id,period,amount,unit\n"
        "A,2025-01,100,ARR\n"
        "A,2025-02,110,ARR\n",
        encoding="utf-8",
    )

    result = source_normalize.normalize_to_csv(
        source_path=str(src),
        output_csv=str(out),
        report_json=str(report),
    )

    data = crl.validate_csv(str(out))
    assert data.unit == "ARR"
    assert len(data.rows) == 2
    assert result["source_format"] == "canonical_csv"


def test_period_parses_slash_dates_and_datetime_strings():
    assert source_normalize._period("1/31/2021") == "2021-01"
    assert source_normalize._period("2025-01-01 00:00:00") == "2025-01"
