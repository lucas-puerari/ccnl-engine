"""Assipan art. 50 bis (PDF pp. 64-65): the national production premium.

"determinato in cifra come da tabella seguente a far data dal 1.8.1995",
the euro column "Dal 28.2.2002": one amount a month for each level.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("panificazione-assipan")

_TABLE = {
    "I": Decimal("35.20"),
    "II": Decimal("32.54"),
    "IIIA": Decimal("30.09"),
    "IIIB": Decimal("28.04"),
    "IV": Decimal("23.55"),
    "V": Decimal("20.79"),
    "VI": Decimal("17.60"),
}


@pytest.mark.parametrize(
    "day",
    [date(2023, 1, 1), date(2024, 1, 31), date(2024, 2, 1), date(2027, 12, 31)],
    ids=["first-day", "last-of-the-old-gap", "february-2024", "2027"],
)
def test_the_premium_of_every_level(day: date) -> None:
    """The seven euro amounts, from the first day of the file on."""
    levels = load_ccnl("panificazione-assipan").levels

    got = {lv.code: lv.fixed_allowances[0].monthly.value_at(day) for lv in levels}

    assert got == _TABLE
