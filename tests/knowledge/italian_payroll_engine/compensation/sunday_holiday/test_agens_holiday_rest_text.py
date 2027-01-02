"""Railway agreement of 22 May 2025, art. 29 points 2.2 and 2.4 (PDF pp. 77-78).

A holiday on a Sunday or on the weekly rest day gives "un'altra giornata di riposo
da fruire entro 90 giorni"; a day of pay is due only when the rest cannot be given.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
)
from italian_payroll_engine.inputs import Weekday
from tests.knowledge.italian_payroll_engine.agens_cases import added, notices, run

pytestmark = pytest.mark.census("trasporto-ferroviario-agens")
#: A day of 1/26 of the month in hours of 1/160 (art. 68 point 6, p. 118).
_DAY = Decimal("6.153846")


@pytest.mark.parametrize(
    ("level", "gross"), [("C2", "2138.62"), ("Q1", "3405.09")], ids=["c2", "q1"]
)
def test_all_saints_on_a_sunday_gives_rest_and_no_pay(level: str, gross: str) -> None:
    """1 November 2026 is a Sunday: the month is the ordinary one.

    C2 2,074.62 + 64.00; Q1 2,826.07 + 250.00 + 329.02.
    """
    assert run(level, 11).period_gross == Decimal(gross)


def test_a_holiday_on_another_rest_day_is_named_and_not_paid() -> None:
    """2 June 2026, a Tuesday, on a weekly rest of Tuesday: a day to rest later."""
    result = run("C2", 6, worker={"weekly_rest_day": Weekday.TUESDAY})

    assert result.period_gross == Decimal("2138.62")
    assert "holiday_rest_day_banked" in notices(result)


def test_the_civil_holidays_on_a_sunday_stay_paid_by_the_law() -> None:
    """L. 260/1949 art. 5: 25 April 2027 is a Sunday and adds a day of pay.

    C2 in April 2027: 2,138.62 + 2,138.62 / 26 = 2,138.62 + 82.25 = 2,220.87.
    """
    result = run("C2", 4, year=2027)

    assert result.period_gross == Decimal("2220.87")


@pytest.mark.parametrize(
    ("level", "paid"), [("C2", "82.25"), ("Q1", "121.35")], ids=["c2", "q1"]
)
def test_a_rest_not_given_is_paid_a_day(level: str, paid: str) -> None:
    """The caller states the day: 2,138.62 / 26; Q1 3,155.09 / 26, without art. 71."""
    event = HolidayWorkEvent(date(2026, 11, 30), unrested_hours=_DAY)

    assert added(level, 11, events=(event,)) == Decimal(paid)


@pytest.mark.parametrize(
    ("event", "paid"),
    [
        (OvertimeEvent(date(2026, 9, 8), hours=Decimal(1)), "23.27"),
        (
            HolidayWorkEvent(
                date(2026, 11, 1), hours=Decimal(8), kind=HolidayWorkKind.HOLIDAY
            ),
            "55.21",
        ),
    ],
    ids=["overtime", "holiday"],
)
def test_the_hour_of_a_quadro_leaves_the_function_allowance_out(
    event: OvertimeEvent | HolidayWorkEvent, paid: str
) -> None:
    """Art. 74 point 2 (p. 123) and art. 76 point 4 (p. 124) do not list art. 71.

    Q1: (2,826.07 + 329.02) / 160 = 19.7193; x 1.18 = 23.27, x 8 x 35% = 55.21.
    """
    assert added("Q1", event.event_date.month, events=(event,)) == Decimal(paid)


def test_a_rest_lost_after_a_call_on_a_holiday_is_overtime() -> None:
    """Art. 29 point 2.3 (p. 77): "il compenso per lavoro straordinario feriale".

    C2, a day of 7.6 hours at 2,138.62 / 160 x 1.18 = 119.87.
    """
    event = OvertimeEvent(date(2026, 11, 30), hours=Decimal("7.6"))

    assert added("C2", 11, events=(event,)) == Decimal("119.87")


def test_the_rest_of_a_sunday_holiday_is_named() -> None:
    """Art. 29 point 2.4 (p. 78): a rest in ninety days, named until it is stated.

    1 November 2026 is a Sunday; so is 25 April 2027, which L. 260/1949 pays.
    """
    lost = HolidayWorkEvent(date(2026, 11, 1), unrested_hours=_DAY)

    assert "holiday_rest_day_banked" in notices(run(month=11))
    assert "holiday_rest_day_banked" not in notices(run(month=11, events=(lost,)))
    assert "holiday_rest_day_banked" not in notices(run(month=4, year=2027))
