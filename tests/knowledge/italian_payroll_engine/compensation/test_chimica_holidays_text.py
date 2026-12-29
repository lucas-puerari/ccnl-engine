"""Chimica: the holidays of art. 11, and what Easter and 4 November no longer pay.

Text of 19 July 2018, art. 11 (PDF p. 55, p. 262 for the Lubrificanti e GPL): a
holiday that falls on a Sunday owes "una giornata di retribuzione calcolata
secondo le norme di cui all'art. 16", 1/25 of the monthly pay (p. 71), without
the EAR of the quadri.  1 November 2026 is a Sunday.

- D1: 2,420.26 / 25 = 96.81; Fibre 2,356.26 / 25 = 94.25; Abrasivi 2,166.50 /
  25 = 86.66; level D of the Lubrificanti e GPL 2,485.00 / 25 = 99.40.
- A1: 3,338.48 / 25 = 133.54, the EAR of 190 out.

The renewal of 15 October 2015 (PDF p. 12) ends the Easter quota: "a decorrere
dal 1 marzo 2017 abolizione del trattamento economico per la Pasqua".  The
8/173 of August for the ex 4 November was of the Abrasivi, "sino all'anno 2016"
(text of 2018, PDF p. 214).
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.knowledge.italian_payroll_engine.chimica_cases import month
from tests.knowledge.italian_payroll_engine.turismo_cases import amount

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_SECTORS = [
    ("D1", None, "2360.26", "2420.26"),
    ("A1", None, "3438.48", "3528.48"),
    ("D1", "fibre", "2300.26", "2356.26"),
    ("D1", "abrasivi", "2114.50", "2166.50"),
    ("D", "lubrificanti", "2425.00", "2485.00"),
]


@pytest.mark.parametrize(
    ("level", "sector", "quota"),
    [
        ("D1", None, "96.81"),
        ("A1", None, "133.54"),
        ("D1", "fibre", "94.25"),
        ("D1", "abrasivi", "86.66"),
        ("D", "lubrificanti", "99.40"),
    ],
)
def test_a_holiday_on_a_sunday_is_a_25th(
    level: str, sector: str | None, quota: str
) -> None:
    """1 November 2026, a Sunday: one 25th of the monthly pay more."""
    result = month(11, level, sector)

    assert amount(result, "sunday_holiday_2026-11-regular") == Decimal(quota)


@pytest.mark.parametrize(
    ("role", "gross"),
    [("turno_semicontinuo", "2770.78"), ("turno_3x7", "2944.73")],
    ids=["turno_semicontinuo", "turno_3x7"],
)
def test_the_shifts_of_the_lubricants_have_none(role: str, gross: str) -> None:
    """Art. 11 of the sector (p. 262): the day workers, the 2x5 and the 2x6.

    The month is 2,485.00 with the 11.5% or the 18.5% of artt. 9/10, and no more.
    """
    result = month(11, "D", "lubrificanti", employment={"roles": frozenset({role})})

    assert result.period_gross == Decimal(gross)


def test_the_abrasivi_have_the_patron_saint_too() -> None:
    """20 September 2026, a Sunday: 2,166.50 / 25 = 86.66 (art. 11 c) 8)."""
    result = month(9, "D1", "abrasivi", employer={"patron_saint_day": "09-20"})

    assert amount(result, "sunday_holiday_2026-09-regular") == Decimal("86.66")


@pytest.mark.parametrize(("level", "sector", "april", "august"), _SECTORS)
def test_easter_and_the_ex_4_november_pay_nothing(
    level: str, sector: str | None, april: str, august: str
) -> None:
    """April (Easter on the 5th) and August pay the month and no more."""
    assert month(4, level, sector).period_gross == Decimal(april)
    assert month(8, level, sector).period_gross == Decimal(august)
