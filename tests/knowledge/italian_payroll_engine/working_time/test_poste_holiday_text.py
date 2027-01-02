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
paid apart; those of a public holiday are (L. 260/1949 art. 5), at a 156th of
1,957.42, 12.5476 an hour: 7.2 hours 90.34, 3.6 hours 45.17, 3 hours 37.64.
A1: 2,595.47 / 156 x 7.2 = 119.79.  Art. 31, Lavoro festivo c. III, p. 85: for
four hours at least on a weekday holiday the worker may choose "in luogo del
compenso straordinario, di fruire di un giorno di riposo compensativo".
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
    """Art. 74: one amount for the day, whatever its hours."""
    event = HolidayWorkEvent(day, hours=Decimal(hours), kind=kind, service=service)
    result = run(
        "regular",
        12,
        ccnl="poste-italiane-k700",
        events=(event,),
        employment={"level_code": level},
    )
    assert amount(result, "_evt0") == Decimal(premium)
    assert not any(i.code == "supplement_hours_not_posted" for i in result.issues)


@pytest.mark.parametrize(
    ("level", "kind", "day", "hours", "service", "due"),
    [
        ("C", _K.HOLIDAY, _HOLIDAY, "7.2", None, "90.34"),
        ("C", _K.HOLIDAY, _HOLIDAY, "3.6", "half_day", "45.17"),
        ("C", _K.HOLIDAY, _CHRISTMAS, "7.2", "special_holiday", "90.34"),
        ("C", _K.REST_DAY, _SUNDAY, "3", "half_day", "37.64"),
        ("A1", _K.HOLIDAY, _HOLIDAY, "7.2", None, "119.79"),
    ],
    ids=["holiday", "holiday-half-day", "special-holiday", "rest-day-half", "level-a1"],
)
def test_the_hours_of_a_holiday_are_paid_besides(
    level: str,
    kind: HolidayWorkKind,
    day: date,
    hours: str,
    service: str | None,
    due: str,
) -> None:
    """L. 260/1949 art. 5: the hours are paid on top of the monthly pay.

    On the weekly rest day a day of rest comes only "per almeno 4 ore" (art.
    37 c. IV, p. 100), so three hours are paid too: a declared reading.
    """
    event = HolidayWorkEvent(day, hours=Decimal(hours), kind=kind, service=service)
    result = run(
        "regular",
        12,
        ccnl="poste-italiane-k700",
        events=(event,),
        employment={"level_code": level},
    )
    assert amount(result, "_evt0_hours") == Decimal(due)


@pytest.mark.parametrize(
    ("day", "service", "premium"),
    [(_HOLIDAY, None, "33.94"), (_CHRISTMAS, "special_holiday", "44.44")],
    ids=["holiday", "special-holiday"],
)
def test_a_day_of_rest_takes_the_place_of_the_hours(
    day: date, service: str | None, premium: str
) -> None:
    """Art. 31, Lavoro festivo c. III, p. 85: the premium alone, and no notice."""
    event = HolidayWorkEvent(
        day,
        hours=Decimal("7.2"),
        kind=_K.HOLIDAY_COMPENSATORY_REST,
        service=service,
    )
    result = run(
        "regular",
        12,
        ccnl="poste-italiane-k700",
        events=(event,),
        employment={"level_code": "C"},
    )
    assert amount(result, "_evt0") == Decimal(premium)
    assert not [i for i in result.pay_items if i.item_id.endswith("_evt0_hours")]
    assert not any(i.code == "supplement_hours_not_posted" for i in result.issues)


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
