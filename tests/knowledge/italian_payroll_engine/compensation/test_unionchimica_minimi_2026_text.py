"""Chimica PMI, Chimica - Concia: the minimi of the 2026 renewal.

Ipotesi of 23 February 2026, "Tabelle retributive", PDF p. 18: the minimi at
31/12/2025 and the increases from 01/01/2026, 01/04/2027, 01/12/2027,
01/06/2028 and 01/12/2028.  Each tranche is the minimo before it plus the
increase; the "aumento a regime" column is off by a cent on A, B, F and H
(165.00 against 164.99 of the tranches, and so on), a rounding of the text,
so the tranches are what the bundle and this test follow.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from itertools import accumulate

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

_DATES = (
    date(2026, 1, 1),
    date(2027, 4, 1),
    date(2027, 12, 1),
    date(2028, 6, 1),
    date(2028, 12, 1),
)

#: p. 18: minimo at 31/12/2025, then the five increases.
_TABLE = {
    "A": ("1648.62", ("42.07", "41.81", "17.56", "50.17", "13.38")),
    "B": ("1781.99", ("48.44", "48.15", "20.22", "57.78", "15.41")),
    "C": ("1977.77", ("55.58", "55.24", "23.20", "66.29", "17.68")),
    "D": ("2206.00", ("61.00", "59.86", "25.14", "71.84", "19.16")),
    "E": ("2380.54", ("63.49", "63.10", "26.50", "75.72", "20.19")),
    "F": ("2636.01", ("67.05", "66.64", "27.99", "79.97", "21.33")),
    "G": ("2900.66", ("72.92", "72.47", "30.44", "86.97", "23.19")),
    "H": ("3093.29", ("75.22", "74.76", "31.40", "89.71", "23.92")),
}


def _expected(code: str) -> tuple[Decimal, ...]:
    base, increases = _TABLE[code]
    return tuple(accumulate((Decimal(i) for i in increases), initial=Decimal(base)))


def test_every_tranche_of_every_level() -> None:
    """8 levels, the five tranches on the minimo of 31/12/2025."""
    levels = load_ccnl("chimica-affini-pmi-unionchimica").levels
    got = {
        lv.code: tuple(lv.base_salary.value_at(day) for day in _DATES) for lv in levels
    }

    assert got == {code: _expected(code)[1:] for code in _TABLE}


@pytest.mark.parametrize(
    ("day", "tranche"),
    [
        (date(2027, 3, 31), 1),
        (date(2027, 4, 1), 2),
        (date(2027, 11, 30), 2),
        (date(2027, 12, 1), 3),
        (date(2028, 5, 31), 3),
        (date(2028, 6, 1), 4),
        (date(2028, 11, 30), 4),
        (date(2028, 12, 1), 5),
    ],
    ids=[
        "eve-april-2027",
        "april-2027",
        "eve-december-2027",
        "december-2027",
        "eve-june-2028",
        "june-2028",
        "eve-december-2028",
        "december-2028",
    ],
)
def test_each_tranche_starts_on_its_date(day: date, tranche: int) -> None:
    """Level D on the eve and on the day of each tranche."""
    (level_d,) = (
        lv
        for lv in load_ccnl("chimica-affini-pmi-unionchimica").levels
        if lv.code == "D"
    )

    assert level_d.base_salary.value_at(day) == _expected("D")[tranche]
