"""
Validation for the retention-local customer_revenue_long_v1 contract.

Canonical columns:
  customer_id, period, amount, unit

Temporary compatibility aliases:
  month -> period
  mrr -> amount, and missing unit defaults to MRR with a warning
"""

from __future__ import annotations

import csv
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Iterable


SCHEMA_NAME = "customer_revenue_long_v1"
REQUIRED_COLUMNS = ("customer_id", "period", "amount", "unit")
OPTIONAL_COLUMNS = ("segment", "revenue_type", "source_ref")
ALLOWED_UNITS = {"ARR", "MRR"}


class CustomerRevenueSchemaError(ValueError):
    """Friendly schema error surfaced before retention math runs."""


@dataclass(frozen=True)
class CanonicalRevenueRow:
    customer_id: str
    period: str
    amount: float
    unit: str
    segment: str = ""
    revenue_type: str = ""
    source_ref: str = ""


@dataclass(frozen=True)
class CanonicalRevenueData:
    rows: list[CanonicalRevenueRow]
    arr_factor: float
    unit: str
    warnings: list[str]


def friendly_error(message: str) -> CustomerRevenueSchemaError:
    return CustomerRevenueSchemaError(f"Invalid {SCHEMA_NAME}: {message}")


def arr_factor_for_unit(unit: str) -> float:
    if unit == "ARR":
        return 1.0
    if unit == "MRR":
        return 12.0
    raise friendly_error(f"unsupported unit {unit!r}; expected ARR or MRR")


def _canonical_period(value: object) -> str:
    s = str(value).strip()
    if re.fullmatch(r"\d{4}-\d{2}", s):
        month = int(s[5:7])
        if 1 <= month <= 12:
            return s
    for fmt in ("%Y-%m-%d", "%Y/%m/%d", "%m/%d/%Y", "%d/%m/%Y", "%b-%y", "%b-%Y", "%B %Y", "%Y%m"):
        try:
            d = datetime.strptime(s, fmt)
            return f"{d.year:04d}-{d.month:02d}"
        except ValueError:
            continue
    raise friendly_error(f"malformed period {value!r}; expected YYYY-MM")


def _field_map(fieldnames: Iterable[str] | None) -> tuple[dict[str, str], list[str]]:
    names = list(fieldnames or [])
    lowered = {name.strip().lower(): name for name in names}
    fmap: dict[str, str] = {}
    warnings: list[str] = []

    customer_aliases = ("customer_id", "customer", "customer id", "id")
    period_aliases = ("period", "month", "date")
    amount_aliases = ("amount", "mrr", "arr", "revenue", "value")

    for alias in customer_aliases:
        if alias in lowered:
            fmap["customer_id"] = lowered[alias]
            break
    for alias in period_aliases:
        if alias in lowered:
            fmap["period"] = lowered[alias]
            if alias == "month":
                warnings.append("Compatibility alias used: 'month' was treated as 'period'.")
            break
    for alias in amount_aliases:
        if alias in lowered:
            fmap["amount"] = lowered[alias]
            if alias == "mrr":
                warnings.append("Compatibility alias used: 'mrr' was treated as 'amount'.")
            break

    if "unit" in lowered:
        fmap["unit"] = lowered["unit"]

    for optional in OPTIONAL_COLUMNS:
        if optional in lowered:
            fmap[optional] = lowered[optional]

    for required in REQUIRED_COLUMNS:
        if required == "unit" and required not in fmap and "amount" in fmap and fmap["amount"].strip().lower() == "mrr":
            continue
        if required not in fmap:
            raise friendly_error(f"missing required column '{required}'")

    return fmap, warnings


def validate_csv(path: str) -> CanonicalRevenueData:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.DictReader(fh)
        fmap, warnings = _field_map(reader.fieldnames)
        rows: list[CanonicalRevenueRow] = []
        units_by_segment: dict[str, str] = {}

        for line_no, row in enumerate(reader, start=2):
            customer_id = str(row.get(fmap["customer_id"], "")).strip()
            if not customer_id:
                raise friendly_error(f"row {line_no} missing customer_id")

            period = _canonical_period(row.get(fmap["period"], ""))

            raw_amount = row.get(fmap["amount"], "")
            if raw_amount is None or str(raw_amount).strip() == "":
                amount = 0.0
            else:
                try:
                    amount = float(str(raw_amount).replace(",", "").replace("$", "").strip())
                except ValueError as exc:
                    raise friendly_error(f"row {line_no} has nonnumeric amount {raw_amount!r}") from exc

            if "unit" in fmap:
                unit = str(row.get(fmap["unit"], "")).strip().upper()
                if not unit:
                    raise friendly_error(f"row {line_no} missing unit")
            else:
                unit = "MRR"
                if not any("missing 'unit'" in w for w in warnings):
                    warnings.append("Compatibility default used: missing 'unit' defaulted to MRR for legacy mrr input.")

            if unit not in ALLOWED_UNITS:
                raise friendly_error(f"row {line_no} has unsupported unit {unit!r}; expected ARR or MRR")

            segment = str(row.get(fmap.get("segment", ""), "")).strip() if "segment" in fmap else ""
            unit_key = segment or "__file__"
            prior_unit = units_by_segment.setdefault(unit_key, unit)
            if prior_unit != unit:
                label = f"segment {segment!r}" if segment else "file"
                raise friendly_error(f"mixed units in {label}: {prior_unit} and {unit}")

            rows.append(
                CanonicalRevenueRow(
                    customer_id=customer_id,
                    period=period,
                    amount=amount,
                    unit=unit,
                    segment=segment,
                    revenue_type=str(row.get(fmap.get("revenue_type", ""), "")).strip() if "revenue_type" in fmap else "",
                    source_ref=str(row.get(fmap.get("source_ref", ""), "")).strip() if "source_ref" in fmap else "",
                )
            )

    if not rows:
        raise friendly_error("CSV has no data rows")

    file_units = {r.unit for r in rows}
    if len(file_units) != 1:
        raise friendly_error(f"mixed units in file: {', '.join(sorted(file_units))}")
    unit = rows[0].unit
    return CanonicalRevenueData(rows=rows, arr_factor=arr_factor_for_unit(unit), unit=unit, warnings=warnings)


def to_matrix(data: CanonicalRevenueData) -> tuple[list[str], list[str], dict[tuple[str, str], float]]:
    customers = sorted({row.customer_id for row in data.rows}, key=_customer_sort_key)
    periods = sorted({row.period for row in data.rows})
    cell = {(row.customer_id, row.period): row.amount for row in data.rows}
    return customers, periods, cell


def _customer_sort_key(customer_id: str) -> tuple[int, int, str]:
    match = re.search(r"(\d+)\s*$", customer_id)
    if match:
        return (0, int(match.group(1)), customer_id)
    try:
        return (0, int(customer_id), customer_id)
    except ValueError:
        return (1, 0, customer_id)
