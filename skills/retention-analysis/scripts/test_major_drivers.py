import csv
from pathlib import Path

from openpyxl import load_workbook

import deliver


MONTHS = [f"2025-{month:02d}" for month in range(1, 13)] + ["2026-01"]


def write_csv(path: Path):
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=["customer_id", "period", "amount", "unit"])
        writer.writeheader()
        for customer, start, end in (
            ("A", 100, 150),
            ("B", 100, 0),
            ("C", 100, 100),
            ("D", 0, 100),
        ):
            for idx, period in enumerate(MONTHS):
                writer.writerow(
                    {
                        "customer_id": customer,
                        "period": period,
                        "amount": end if idx == len(MONTHS) - 1 else start,
                        "unit": "MRR",
                    }
                )


def test_major_drivers_label_formulas_and_left_aligned_headers(tmp_path):
    src = tmp_path / "long.csv"
    out = tmp_path / "out.xlsx"
    write_csv(src)

    deliver.deliver(str(src), str(out), arr_factor=None, lookback=12)

    wb = load_workbook(out, data_only=False)
    ws = wb["Corkscrew"]
    headers = [ws.cell(row=deliver.ROW_MAJOR_HEADER, column=col).value for col in range(1, 8)]
    assert headers == [
        "Period",
        "Customer",
        "Driver",
        "ARR Change",
        "% of Beginning ARR",
        "Prior ARR",
        "Current ARR",
    ]
    assert ws.cell(row=deliver.ROW_MAJOR_HEADER, column=1).alignment.horizontal == "left"

    first_data_row = deliver.ROW_MAJOR_FIRST
    values = [ws.cell(row=first_data_row, column=col).value for col in range(1, 8)]
    assert values[:3] == ["2026-01", "B", "Churn"]
    for col in (4, 5, 6, 7):
        assert isinstance(ws.cell(row=first_data_row, column=col).value, str)
        assert ws.cell(row=first_data_row, column=col).value.startswith("=")


def test_major_drivers_prior_current_arr_trace_to_raw_data(tmp_path):
    src = tmp_path / "long.csv"
    out = tmp_path / "out.xlsx"
    write_csv(src)

    deliver.deliver(str(src), str(out), arr_factor=None, lookback=12)

    ws = load_workbook(out, data_only=False)["Corkscrew"]
    first_data_row = deliver.ROW_MAJOR_FIRST
    headers = {
        ws.cell(row=deliver.ROW_MAJOR_HEADER, column=col).value: col
        for col in range(1, 8)
    }
    prior_formula = ws.cell(row=first_data_row, column=headers["Prior ARR"]).value
    current_formula = ws.cell(row=first_data_row, column=headers["Current ARR"]).value

    assert "SUMIFS('Raw Data'!" in prior_formula
    assert "SUMIFS('Raw Data'!" in current_formula
    assert "$B33" in prior_formula
    assert "$B33" in current_formula
    assert prior_formula != "=1200"
    assert current_formula != "=0"


def test_major_drivers_pct_uses_beginning_arr_row_not_literal(tmp_path):
    src = tmp_path / "long.csv"
    out = tmp_path / "out.xlsx"
    write_csv(src)

    deliver.deliver(str(src), str(out), arr_factor=None, lookback=12)

    ws = load_workbook(out, data_only=False)["Corkscrew"]
    pct_formula = ws.cell(row=deliver.ROW_MAJOR_FIRST, column=5).value

    assert pct_formula == f"=IFERROR(ABS(D{deliver.ROW_MAJOR_FIRST})/B${deliver.ROW_BEGIN},0)"


def test_major_drivers_excludes_new_customers_from_retention_movers(tmp_path):
    src = tmp_path / "long.csv"
    out = tmp_path / "out.xlsx"
    write_csv(src)

    deliver.deliver(str(src), str(out), arr_factor=None, lookback=12)

    ws = load_workbook(out, data_only=False)["Corkscrew"]
    drivers = [
        ws.cell(row=row, column=3).value
        for row in range(deliver.ROW_MAJOR_FIRST, deliver.ROW_MAJOR_FIRST + 10)
        if ws.cell(row=row, column=3).value
    ]

    assert drivers == ["Churn", "Upsell"]
    assert "New" not in drivers


def test_major_drivers_dedupes_displayed_segment_customer_driver_change():
    wb = deliver.Workbook()
    ws = wb.active
    duplicate_rows = [
        {
            "segment": "Core",
            "period": "2026-01",
            "customer": "A",
            "driver": "Upsell",
            "prior_arr": 1200.0,
            "current_arr": 1800.0,
            "change_arr": 600.0000001,
            "pct_base": 0.5,
        },
        {
            "segment": "Core",
            "period": "2026-02",
            "customer": "A",
            "driver": "Upsell",
            "prior_arr": 1200.0,
            "current_arr": 1800.0,
            "change_arr": 600.0000002,
            "pct_base": 0.5,
        },
    ]

    deliver.write_major_drivers_sheet(ws, [], [], {}, 12.0, 12, rows=duplicate_rows)

    assert ws.cell(row=deliver.ROW_MAJOR_FIRST, column=1).value == "Core"
    assert ws.cell(row=deliver.ROW_MAJOR_FIRST + 1, column=1).value is None
