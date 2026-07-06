import argparse
from pathlib import Path

from openpyxl import Workbook, load_workbook

import arr_to_bookings


def write_wide_source(path: Path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Data"
    ws.append(["Customer", "Jan-2025", "Feb-2025", "Mar-2025", "Apr-2025", "May-2025", "Jun-2025"])
    ws.append(["Base A", 100, 100, 100, 100, 100, 100])
    ws.append(["Base B", 100, 100, 100, 100, 100, 100])
    ws.append(["Major New", 0, 0, 60, 60, 60, 60])
    ws.append(["Small New", 0, 0, 10, 10, 10, 10])
    ws.append(["Major Upsell", 100, 100, 100, 150, 150, 150])
    wb.save(path)


def build_bookings(tmp_path):
    src = tmp_path / "source.xlsx"
    out = tmp_path / "bookings.xlsx"
    write_wide_source(src)
    args = argparse.Namespace(
        source=str(src),
        out=str(out),
        sheet=None,
        neg_policy="leave",
        actuals_through=None,
        arr_factor=None,
        max_customers=5000,
    )
    arr_to_bookings.build(args)
    return load_workbook(out, data_only=False)


def test_summary_replaces_largest_deal_rows_with_major_deal_counts(tmp_path):
    wb = build_bookings(tmp_path)
    ws = wb["Quarterly Bookings"]
    labels = [ws.cell(row=row, column=1).value for row in range(1, 25)]

    assert "   Largest new deal ($)" not in labels
    assert "   Largest new deal (customer)" not in labels
    assert "   Major new deals (# >= 10% of ending ARR)" in labels
    assert "   Major upsells (# >= 10% of ending ARR)" in labels


def test_major_deals_sheet_uses_retention_style_schema_and_threshold_formulas(tmp_path):
    wb = build_bookings(tmp_path)
    ws = wb["Major Deals"]

    headers = [ws.cell(row=3, column=col).value for col in range(1, 7)]
    assert headers == [
        "Period",
        "Customer",
        "Driver",
        "Customer ARR Change",
        "% of Ending ARR",
        "Ending Total ARR",
    ]
    assert ws["A1"].value == "Major Deals (>= 10% of ending ARR)"
    assert ws["D4"].value.startswith("='Bookings Detail'!")
    assert ws["E4"].value.startswith("=IFERROR(ABS(D4)/SUM('Bookings Detail'!")
    assert ws["F4"].value.startswith("=SUM('Bookings Detail'!")


def test_major_deals_sheet_includes_new_and_upsell_but_excludes_small_new(tmp_path):
    wb = build_bookings(tmp_path)
    ws = wb["Major Deals"]
    rows = [
        tuple(ws.cell(row=row, column=col).value for col in range(1, 4))
        for row in range(4, 10)
        if ws.cell(row=row, column=1).value
    ]

    assert ("2025-03", "Major New", "New") in rows
    assert ("2025-04", "Major Upsell", "Upsell") in rows
    assert all(customer != "Small New" for _, customer, _ in rows)
