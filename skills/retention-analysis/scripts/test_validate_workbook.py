import json

from openpyxl import Workbook
import pytest

import validate_workbook


def test_validation_receipt_reports_required_fields(tmp_path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Corkscrew"
    ws["A1"] = "Demo"
    path = tmp_path / "book.xlsx"
    receipt = tmp_path / "receipt.json"
    wb.save(path)

    validate_workbook.validate(
        workbook=str(path),
        receipt=str(receipt),
        source_file="source.xlsx",
        compute_json=None,
        lookback=12,
        actuals_through="2026-06",
        libreoffice_recalculated=False,
    )

    data = json.loads(receipt.read_text(encoding="utf-8"))
    assert set(data) >= {
        "invoked_skill_name",
        "source_file",
        "output_files",
        "formula_error_count",
        "generated_sheet_merge_count",
        "raw_data_merge_count",
        "external_check_max_variance",
        "actuals_through",
        "comparison_basis",
        "libreoffice_recalculated",
        "blocked_metrics",
        "follow_up_requests",
    }
    assert data["blocked_metrics"] == []
    assert data["follow_up_requests"] == []


def test_validation_rejects_major_driver_pct_literal_denominator(tmp_path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Corkscrew"
    ws["D32"] = "ARR Change"
    ws["E32"] = "% of Beginning ARR"
    ws["D33"] = "=C33-B33"
    ws["E33"] = "=IFERROR(ABS(D33)/3600,0)"
    path = tmp_path / "book.xlsx"
    receipt = tmp_path / "receipt.json"
    wb.save(path)

    with pytest.raises(SystemExit):
        validate_workbook.validate(
            workbook=str(path),
            receipt=str(receipt),
            source_file="source.xlsx",
            compute_json=None,
            lookback=12,
        )

    data = json.loads(receipt.read_text(encoding="utf-8"))
    assert "major_driver_pct_literal_denominator" in data["blocked_metrics"]
