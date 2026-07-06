import csv
from pathlib import Path

import compute
import customer_revenue_long as crl


def write_csv(path: Path, fieldnames, rows):
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def test_to_matrix_loads_canonical_customer_revenue_long_v1(tmp_path):
    src = tmp_path / "canonical.csv"
    write_csv(
        src,
        ["customer_id", "period", "amount", "unit"],
        [
            {"customer_id": "A", "period": "2025-01", "amount": "100", "unit": "MRR"},
            {"customer_id": "A", "period": "2025-02", "amount": "150", "unit": "MRR"},
            {"customer_id": "B", "period": "2025-01", "amount": "0", "unit": "MRR"},
            {"customer_id": "B", "period": "2025-02", "amount": "200", "unit": "MRR"},
        ],
    )

    data = crl.validate_csv(str(src))
    customers, periods, cell = crl.to_matrix(data)

    assert customers == ["A", "B"]
    assert periods == ["2025-01", "2025-02"]
    assert cell[("A", "2025-01")] == 100.0
    assert cell[("B", "2025-02")] == 200.0
    assert data.arr_factor == 12.0


def test_compute_loads_canonical_csv_through_validator(tmp_path):
    src = tmp_path / "canonical.csv"
    write_csv(
        src,
        ["customer_id", "period", "amount", "unit"],
        [
            {"customer_id": "A", "period": "2025-01", "amount": "100", "unit": "ARR"},
            {"customer_id": "A", "period": "2025-02", "amount": "150", "unit": "ARR"},
        ],
    )

    rows, arr_factor, warnings = compute.load_customer_revenue_csv(str(src))

    assert [(r.customer_id, r.month, r.mrr) for r in rows] == [
        ("A", "2025-01", 100.0),
        ("A", "2025-02", 150.0),
    ]
    assert arr_factor == 1.0
    assert warnings == []


def test_legacy_month_mrr_still_warns_and_defaults_to_mrr(tmp_path):
    src = tmp_path / "legacy.csv"
    write_csv(
        src,
        ["customer_id", "month", "mrr"],
        [{"customer_id": "A", "month": "2025-01", "mrr": "100"}],
    )

    data = crl.validate_csv(str(src))

    assert data.unit == "MRR"
    assert data.arr_factor == 12.0
    assert any("month" in warning for warning in data.warnings)
    assert any("mrr" in warning for warning in data.warnings)
