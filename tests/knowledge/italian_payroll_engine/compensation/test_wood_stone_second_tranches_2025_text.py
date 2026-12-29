"""The signed Art. 44 January 2025 second-tranche tables, PDF pp. 5-11."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"
_TABLES = (
    (
        "lapidei",
        (
            ("1", "2210.41", "67.86", "2278.27"),
            ("2", "2072.40", "63.62", "2136.02"),
            ("3", "1804.69", "55.40", "1860.09"),
            ("4", "1692.42", "51.96", "1744.38"),
            ("5", "1628.71", "50.00", "1678.71"),
            ("6", "1553.78", "47.10", "1601.48"),
            ("7", "1444.53", "44.35", "1488.88"),
        ),
    ),
    (
        "legno_pmi",
        (
            ("AS", "2123.33", "68.02", "2191.35"),
            ("A", "1979.15", "63.41", "2042.56"),
            ("B", "1809.09", "57.96", "1867.05"),
            ("CS", "1730.46", "55.44", "1785.90"),
            ("C", "1651.03", "52.89", "1703.92"),
            ("D", "1560.71", "50.00", "1610.71"),
            ("E", "1478.00", "47.35", "1525.35"),
            ("F", "1388.70", "44.49", "1433.19"),
        ),
    ),
    (
        "lapidei_pmi",
        (
            ("1", "2225.34", "67.86", "2293.20"),
            ("2", "2086.39", "63.62", "2150.01"),
            ("3", "1816.88", "55.40", "1872.28"),
            ("4", "1703.85", "51.96", "1755.81"),
            ("5", "1639.71", "50.00", "1689.71"),
            ("6", "1564.27", "47.70", "1611.97"),
            ("7", "1454.29", "44.35", "1498.64"),
        ),
    ),
)


@pytest.mark.parametrize(
    ("sector", "rows"), _TABLES, ids=["lapidei", "legno_pmi", "lapidei_pmi"]
)
def test_second_tranche_entire_table(
    sector: str, rows: tuple[tuple[str, str, str, str], ...]
) -> None:
    """Every printed increase reconciles to the dated January minimum."""
    agreement = load_ccnl(_ID)
    for grade, previous, increase, current in rows:
        minimum = agreement.level_by_code(grade)
        salary = (
            minimum.base_salary
            if sector == "lapidei"
            else minimum.base_salary_by_subsector[sector]
        )
        # The signed artisan stone level 6 prints 47.10, but its final
        # column implies 47.70; the dated minimum follows that final column.
        difference = (
            Decimal("0.60") if sector == "lapidei" and grade == "6" else Decimal(0)
        )
        assert Decimal(previous) + Decimal(increase) + difference == Decimal(current)
        assert salary.value_at(date(2024, 12, 31)) == Decimal(previous)
        assert salary.value_at(date(2025, 1, 1)) == Decimal(current)
