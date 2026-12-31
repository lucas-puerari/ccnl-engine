"""INPS circular 130/2026, paragraph 6: contractual pauses are not leave."""

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.parental.handlers import _top_up_days
from italian_payroll_engine.absence.insured.parental.inputs import (
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.absence.insured.parental.rules import (
    allocate,
    indemnity,
    vertical_leave_days,
)
from italian_payroll_engine.absence.insured.parental.top_up.rules import (
    ParentalTopUp,
    top_up_integration,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.rules import MonthPay

_ZERO, _EIGHT = Decimal(0), Decimal(8)
_MON_WED = (_EIGHT,) * 3 + (_ZERO,) * 4
_TUE_THU = (_ZERO,) + (_EIGHT,) * 3 + (_ZERO,) * 3
_RATES = load_insured_absence_rates().parental


def _leave(first: date, last: date, *, prolonged: bool = False) -> ParentalLeaveEvent:
    return ParentalLeaveEvent(
        first,
        last,
        date(2025, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
        date(2025, 9, 1),
        prolonged=prolonged,
    )


def test_example_10_workdays_and_weekends_not_contractual_pauses() -> None:
    """Example 10: 2+2+3+2+1 = 10, with Monday of other leave excluded."""
    days = vertical_leave_days(date(2026, 6, 2), date(2026, 6, 16), _MON_WED)
    assert len(days - {date(2026, 6, 15)}) == 10
    assert {
        date(2026, 6, 6),
        date(2026, 6, 7),
        date(2026, 6, 13),
        date(2026, 6, 14),
    } <= days
    assert date(2026, 6, 4) not in days


def test_example_11_second_weekend_belongs_to_other_leave() -> None:
    """Example 11: 3+2+2+1 = 8; second weekend follows another absence."""
    first = vertical_leave_days(date(2026, 6, 2), date(2026, 6, 10), _TUE_THU)
    last = vertical_leave_days(date(2026, 6, 17), date(2026, 6, 17), _TUE_THU)
    assert len(first | last) == 8
    assert date(2026, 6, 6) in first
    assert date(2026, 6, 13) not in first | last


def test_example_12_alternate_weeks_with_a_return_to_work() -> None:
    """Example 12: 5+2+2+4 = 13, then 5; pause week and later rest excluded."""
    first = vertical_leave_days(date(2026, 6, 1), date(2026, 6, 18), (_EIGHT,) * 7)
    pause = {date(2026, 6, d) for d in range(8, 13)}
    second = vertical_leave_days(date(2026, 6, 29), date(2026, 7, 3), (_EIGHT,) * 7)
    assert len(first - pause) == 13
    assert len(second) == 5
    assert date(2026, 6, 20) not in first | second


def test_june_eighty_percent_counts_fourteen_workdays_eight_rest_days() -> None:
    """June 2026: 14 Mon-Wed + 8 Sat-Sun = 22; 1247.175 x .8 x 22/30 = 731.68."""
    event = _leave(date(2026, 6, 1), date(2026, 6, 30))
    days = allocate(event, _RATES, weekday_hours=_MON_WED)
    assert len(days.rates) == 22
    assert all(rate == Decimal("0.80") for rate in days.rates.values())
    assert indemnity(
        days, event.started_on, event.ended_on, Decimal("1247.175") / 30
    ) == Decimal("731.68")
    assert len(allocate(event, _RATES).rates) == 30


@pytest.mark.parametrize(
    ("first", "last", "expected"),
    [
        (date(2026, 6, 4), date(2026, 6, 10), 3),
        (date(2026, 6, 1), date(2026, 6, 7), 3),
        (date(2026, 6, 4), date(2026, 6, 7), 0),
        (date(2026, 6, 29), date(2026, 7, 8), 8),
    ],
)
def test_off_day_edges_and_month_boundary(
    first: date, last: date, expected: int
) -> None:
    """Leading and trailing pauses are not a day of leave or a counter day."""
    assert (
        len(allocate(_leave(first, last), _RATES, weekday_hours=_MON_WED).rates)
        == expected
    )


def test_contractual_top_up_uses_only_the_covered_days_and_cap() -> None:
    """At 50%, 3 eligible days x (50 - 30) = 60, never 7 x 20."""
    event = replace(
        _leave(date(2026, 6, 1), date(2026, 6, 7)),
        taken=ParentalLeaveTaken(90, 90, 0),
        topped_up_days_before=0,
    )
    days = allocate(event, _RATES, weekday_hours=_MON_WED)
    rule = ParentalTopUp.model_validate({
        "rate": "0.5",
        "max_days": 5,
        "provenance": {"status": "missing"},
    })
    pay = cast("MonthPay", SimpleNamespace(monthly=Decimal(3000)))
    selected = _top_up_days(
        event, days, (event.started_on, event.ended_on), rule, Decimal("0.30")
    )
    assert len(selected) == 3
    assert top_up_integration(selected, days.rates, Decimal(100), rule, pay) == Decimal(
        60
    )
    final = replace(event, topped_up_days_before=4)
    assert _top_up_days(
        final, days, (event.started_on, event.ended_on), rule, Decimal("0.30")
    ) == [date(2026, 6, 1)]


def test_prolongation_uses_the_same_covered_days() -> None:
    """The art. 33 extension still cannot be taken in contractual pauses."""
    days = allocate(
        _leave(date(2026, 6, 1), date(2026, 6, 7), prolonged=True),
        _RATES,
        weekday_hours=_MON_WED,
    )
    assert len(days.rates) == 3
    assert set(days.rates.values()) == {Decimal("0.30")}
