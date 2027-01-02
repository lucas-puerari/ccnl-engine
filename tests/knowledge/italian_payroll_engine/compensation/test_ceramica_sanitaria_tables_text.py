"""Ceramica sanitaria e stoviglieria: tables of 22 July 2024 and art. 44.

Renewal tables, "Ceramica sanitaria e stoviglieria": minimo and IPO from July
2026 (PDF p. 1) and from June 2027 (p. 3), one row a level; F has no IPO.
Art. 44 of the CCNL of 2014 (PDF p. 64 of the CNEL copy): in July "una
gratifica feriale nella misura del 12% del totale di minimo contrattuale e
IPO".  Level A, July 2026: (2,340.51 + 391.28) x 12% = 327.81; F: 1,602.65 x
12% = 192.32.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.pay_item.facade import (
    BaseSalaryEarning,
    FixedAllowanceEarning,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

_ID = "ceramica-sanitaria-stoviglieria-confindustria"

#: Level: IPO from July 2026, minimo from June 2027.
_TABLE = {
    "A": ("391.28", "2400.50"),
    "B1": ("344.11", "2222.70"),
    "B2": ("197.89", "2222.70"),
    "C1": ("272.16", "1979.65"),
    "C2": ("222.19", "1979.65"),
    "C3": ("166.07", "1979.65"),
    "D1": ("310.06", "1777.44"),
    "D2": ("173.58", "1777.44"),
    "D3": ("123.34", "1777.44"),
    "E1": ("180.09", "1656.05"),
    "E2": ("85.08", "1656.05"),
    "E3": ("34.98", "1656.05"),
    "F": ("0", "1644.34"),
}


@pytest.mark.census("ceramica-sanitaria-stoviglieria-confindustria")
@pytest.mark.parametrize("level", _TABLE)
def test_the_minimo_of_june_2027(level: str) -> None:
    """The July 2027 payslip carries the last step of the renewal."""
    result = regular_period(ccnl_id=_ID, level_code=level, year=2027, month=7)

    (base,) = [i for i in result.pay_items if isinstance(i, BaseSalaryEarning)]
    assert base.amount == Decimal(_TABLE[level][1])


@pytest.mark.census("ceramica-sanitaria-stoviglieria-confindustria")
@pytest.mark.parametrize("level", _TABLE)
def test_the_ipo_of_july_2026(level: str) -> None:
    """The IPO is its own element of the monthly pay."""
    result = regular_period(ccnl_id=_ID, level_code=level, month=8)

    ipo = [
        i.amount
        for i in result.pay_items
        if isinstance(i, FixedAllowanceEarning) and i.allowance_code == "IPO"
    ]
    assert sum(ipo, Decimal(0)) == Decimal(_TABLE[level][0])


@pytest.mark.census("ceramica-sanitaria-stoviglieria-confindustria")
@pytest.mark.parametrize(("level", "amount"), [("A", "327.81"), ("F", "192.32")])
def test_the_gratifica_feriale_of_july(level: str, amount: str) -> None:
    """12% of the minimo and the IPO; the 172.00 of the quadri stays out."""
    result = regular_period(ccnl_id=_ID, level_code=level, month=7)

    paid = [i for i in result.pay_items if i.item_id.startswith("holiday_bonus")]
    assert sum((i.amount for i in paid), Decimal(0)) == Decimal(amount)
