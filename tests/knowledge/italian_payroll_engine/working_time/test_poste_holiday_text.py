"""Poste arts. 37 and 74, annex 11, pp. 100, 145 and 179: holiday work.

Art. 74, Lavoro festivo: "La misura giornaliera della maggiorazione" is on "la
retribuzione base giornaliera costituita da 1/312 del minimo tabellare e
dell'indennità di contingenza" of the year, a 26th of the month; c. IV: for at
most half the hours of the day, two at least, it "viene ridotta del 50%".
Annex 11, level C: 45.08% on a holiday, 59.03% at Christmas, New Year, Easter
and mid-August, 29.71% for the ordinary Sunday of a shift worker.

Level C, from September 2026: 1,957.42 / 26 = 75.2854 a day.  Holiday 33.94,
half 16.97; Christmas 44.44; Sunday 22.37, half 11.18.  A1: 2,595.47 / 26 x
34.59% = 34.53.  F: 1,598.04 / 26 x 54.99% = 33.80.  The weekly day of rest is
paid like a holiday and rested later (art. 37 c. IV), so its hours are not
paid apart; those of a public holiday are (L. 260/1949 art. 5): the engine
names them without paying them.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import amount, run

pytestmark = pytest.mark.census("poste-italiane-k700")

_K = HolidayWorkKind
_HOLIDAY = date(2026, 12, 8)
_CHRISTMAS = date(2026, 12, 25)
_SUNDAY = date(2026, 12, 13)


@pytest.mark.parametrize(
    ("level", "kind", "day", "hours", "service", "premium"),
    [
        ("C", _K.HOLIDAY, _HOLIDAY, "7.2", None, "33.94"),
        ("C", _K.HOLIDAY, _HOLIDAY, "3.6", "half_day", "16.97"),
        ("C", _K.HOLIDAY, _CHRISTMAS, "7.2", "special_holiday", "44.44"),
        ("C", _K.SUNDAY, _SUNDAY, "7.2", None, "22.37"),
        ("C", _K.SUNDAY, _SUNDAY, "3.6", "half_day", "11.18"),
        ("C", _K.REST_DAY, _SUNDAY, "6", None, "33.94"),
        ("C", _K.REST_DAY, _SUNDAY, "3", "half_day", "16.97"),
        ("A1", _K.HOLIDAY, _HOLIDAY, "7.2", None, "34.53"),
        ("F", _K.HOLIDAY, _HOLIDAY, "7.2", None, "33.80"),
    ],
    ids=[
        "holiday",
        "holiday-half-day",
        "special-holiday",
        "sunday",
        "sunday-half-day",
        "rest-day",
        "rest-day-half",
        "level-a1",
        "level-f",
    ],
)
def test_the_premium_of_the_day(
    level: str,
    kind: HolidayWorkKind,
    day: date,
    hours: str,
    service: str | None,
    premium: str,
) -> None:
    """Art. 74: one amount for the day, and the hours of a holiday apart.

    On the weekly rest day a day of rest comes only "per almeno 4 ore" (art.
    37 c. IV, p. 100): the three hours are due apart, a declared reading, and
    the run says it does not post them.
    """
    event = HolidayWorkEvent(day, hours=Decimal(hours), kind=kind, service=service)
    result = run(
        "regular",
        12,
        ccnl="poste-italiane-k700",
        events=(event,),
        employment={"level_code": level},
    )
    assert amount(result, "_evt0") == Decimal(premium)
    named = any(i.code == "supplement_hours_not_posted" for i in result.issues)
    unrested = kind is _K.REST_DAY and service == "half_day"
    assert named is (kind is _K.HOLIDAY or unrested)


@pytest.mark.parametrize(
    ("level", "premium"),
    [
        ("F", "33.80"),
        ("E", "33.94"),
        ("D", "33.96"),
        ("C", "33.94"),
        ("B", "35.23"),
        ("A2", "34.32"),
        ("A1", "34.53"),
    ],
)
def test_six_hours_of_the_night(level: str, premium: str) -> None:
    """Art. 74, Lavoro notturno: 1/6 of the day an hour, the rate of annex 11.

    Art. 31, p. 87: the hours between 21 and 7.  E: 1,732.80 / 156 x 6 x 50.92%.
    """
    event = NightShiftEvent(date(2026, 12, 15), hours=Decimal(6))
    result = run(
        "regular",
        12,
        ccnl="poste-italiane-k700",
        events=(event,),
        employment={"level_code": level},
    )
    assert amount(result, "_evt0") == Decimal(premium)
