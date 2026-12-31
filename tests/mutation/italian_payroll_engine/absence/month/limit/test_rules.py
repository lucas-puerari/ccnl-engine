"""The most the unpaid days and hours of a month deduct.

A month of 2,200.00 with 22 payable days, 100.00 each; half of it is 1,100.00.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.month.limit.rules import (
    MonthLimit,
    hours_deducted,
    touched,
)
from italian_payroll_engine.events import AbsenceEvent

_D = Decimal
_LIMIT = MonthLimit(
    pay=_D(2200),
    quota=_D(100),
    month=22,
    left=22,
    worked=0,
    hours=_D(0),
    per_day=False,
    cap=_D(2200),
)


@pytest.mark.parametrize(
    ("left", "worked", "hours", "limit"),
    [
        (22, 0, 0, 1100),  # no whole day: half of the month
        (22, 0, 600, 1700),  # the hours on top of it
        (22, 0, 1200, 2200),  # never more than the pay
        (22, 1, 1200, 2100),  # a day no absence touches is paid
        (22, 3, 1200, 1900),
        (5, 5, 0, 1700),  # 17 whole days
        (5, 2, 200, 1900),  # and hours in three of the others
        (5, 2, 400, 2000),  # more than those three days are worth
        (22, 22, 300, 1100),
    ],
)
def test_the_hours_leave_the_days_worked_their_pay(
    left: int, worked: int, hours: int, limit: int
) -> None:
    """The days left keep a quota less the hours, the untouched ones a whole one."""
    month = replace(_LIMIT, left=left, worked=worked, hours=_D(hours))
    assert month.amount() == _D(limit)


def test_more_whole_days_raise_the_limit() -> None:
    """Five days left are 1,700.00, two of them absent too 1,900.00."""
    month = replace(_LIMIT, left=5, worked=1)
    assert [month.amount(n) for n in (0, 2)] == [_D(1700), _D(1900)]


def test_one_quota_for_each_day_ignores_the_hours() -> None:
    """The clause of Commercio leaves one quota, none when no day is left."""
    month = replace(_LIMIT, left=5, worked=3, hours=_D(900), per_day=True)
    assert month.amount() == _D(2100)
    assert month.amount(5) == _D(2200)
    assert replace(month, one=_D("0.5")).amount() == _D(2150)
    assert replace(month, one=2).amount() == _D(2000)
    assert replace(month, one=2, per_day=False, hours=_D(0)).amount() == _D(1700)


def test_the_pay_of_the_run_is_a_cap() -> None:
    """An element outside the quota makes the two differ."""
    assert replace(_LIMIT, left=0, cap=_D(2150)).amount() == _D(2150)


def test_days_outside_employment_already_use_the_monthly_allowance() -> None:
    """Four of the eleven quotas were already withheld, leaving EUR 700."""
    month = replace(
        _LIMIT, pay=_D(1800), cap=_D(1800), month=18, left=18, worked=18, out=4
    )
    assert month.amount() == _D(700)


def test_the_limit_is_in_cents() -> None:
    """2,124.32 less one twenty-second, 96.56 = 2,027.76."""
    pay = _D("2124.32")
    month = replace(_LIMIT, pay=pay, quota=pay / 22, worked=1, hours=pay, cap=pay)
    assert month.amount() == _D("2027.76")


_JULY = tuple(date(2026, 7, n) for n in range(1, 32))


@pytest.mark.parametrize(
    ("hours", "last", "changes", "days"),
    [
        (12, 1, {}, 1),  # one date holds twelve hours
        (13, 1, {}, 31),  # not thirteen: the days are not known
        (24, 2, {}, 2),
        (25, 2, {"no_pay_due": False}, 31),
        (176, 30, {}, 30),
        (168, 1, {"working_days": 1}, 1),  # whole days say which they are
        (168, 1, {"no_pay_due": True}, 1),
    ],
)
def test_the_dates_that_cannot_hold_the_hours_touch_the_whole_month(
    hours: int, last: int, changes: dict[str, bool | int], days: int
) -> None:
    """168 hours on one date say nothing of the other days."""
    event = AbsenceEvent(date(2026, 7, 1), _D(hours), end_date=date(2026, 7, last))
    event = replace(event, **changes)  # type: ignore[arg-type]

    assert touched((event,), frozenset(), _JULY) == frozenset(_JULY[:days])


def test_the_days_absent_are_touched_too() -> None:
    """The days held whole and the dates of every absence, together."""
    first, second, third = _JULY[:3]
    events = (AbsenceEvent(first, _D(4)), AbsenceEvent(second, _D(4)))
    assert touched(events, frozenset({third}), _JULY) == {first, second, third}


def test_the_hours_are_of_the_absences_without_days() -> None:
    """Whole days and absences without any pay are in the count of the days."""
    day = date(2026, 7, 1)
    events = (
        AbsenceEvent(day, _D(8), working_days=1),
        AbsenceEvent(day, _D(8), no_pay_due=True),
        AbsenceEvent(day, _D(8), no_pay_due=False),
        AbsenceEvent(day, _D(8)),
    )
    amounts = (_D(1), _D(10), _D(100), _D(1000))
    assert hours_deducted(events, amounts) == _D(1100)
    zero = hours_deducted((), ())
    assert (zero, type(zero)) == (_D(0), Decimal)
    with pytest.raises(ValueError, match="shorter"):
        hours_deducted(events, amounts[:-1])
