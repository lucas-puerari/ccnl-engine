"""How much of the pay of a month its unpaid absences may deduct."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.month.rules import (
    deduction_limit,
    month_method,
    paid_quotas,
    payable,
    shares,
    span_days,
    week_of_five,
)
from italian_payroll_engine.event.facade import AbsenceEvent

_D = Decimal
_JULY = span_days(date(2026, 7, 1), date(2026, 7, 31))


def test_the_span_holds_both_ends() -> None:
    """July has 31 days."""
    assert len(_JULY) == 31
    assert (_JULY[0], _JULY[-1]) == (date(2026, 7, 1), date(2026, 7, 31))
    assert span_days(date(2026, 7, 1), date(2026, 7, 1)) == (date(2026, 7, 1),)


@pytest.mark.parametrize(
    ("method", "week_days", "expected"),
    [
        (DailyDivisorMethod.BY_26, None, 27),
        (DailyDivisorMethod.BY_26, 5, 27),
        (DailyDivisorMethod.BY_22, None, 23),
        (DailyDivisorMethod.BY_22, 5, 23),
        (DailyDivisorMethod.BY_22, 6, 27),
        (DailyDivisorMethod.BY_HOURLY, 6, 23),
        (DailyDivisorMethod.BY_MONTH_HOURS, 6, 23),
        (DailyDivisorMethod.BY_30, 6, 31),
    ],
)
def test_the_divisor_counts_its_days(
    method: DailyDivisorMethod, week_days: int | None, expected: int
) -> None:
    """July 2026: 27 Mondays to Saturdays, 23 Mondays to Fridays."""
    assert payable(_JULY, method, week_days) == expected


@pytest.mark.parametrize("divisor", [22, 26])
@pytest.mark.parametrize("month", range(20, 28))
def test_the_deduction_of_every_count_of_days(divisor: int, month: int) -> None:
    """Every absence of 1 to ``month`` days, in quotas of the divisor.

    The deduction never falls as the absence grows, is never above the pay
    nor above one quota a day (the worker is never paid less than the quotas
    alone would leave), and is one quota a day up to half of the month.  In a
    month of at most one payable day more than the divisor the days worked
    are paid at least one quota each while they are fewer than half.
    """
    quota, pay = _D(1), _D(divisor)
    before = _D(0)
    for absent in range(1, month + 1):
        left = month - absent
        deducted = min(_D(absent), deduction_limit(pay, quota, left, month))
        assert before <= deducted <= min(_D(absent), pay)
        if 2 * absent <= month:
            assert deducted == absent
        if 2 * left < month <= divisor + 1:
            assert pay - deducted >= left
        before = deducted
    assert before == min(month, divisor)


def test_a_week_of_six_at_a_twenty_second() -> None:
    """July, 27 days at 1/22: half is 13, then 13, 17 left at 9 and 26 at 21."""
    limits = [deduction_limit(_D(22), _D(1), 27 - n, 27) for n in (13, 14, 18, 26)]
    assert limits == [_D(13), _D(13), _D(13), _D(21)]
    assert deduction_limit(_D(22), _D(1), 0, 27) == _D(22)


@pytest.mark.parametrize(
    ("method", "week_days", "expected"),
    [
        (None, None, DailyDivisorMethod.BY_26),
        (None, 5, DailyDivisorMethod.BY_26),
        (DailyDivisorMethod.BY_22, 5, DailyDivisorMethod.BY_22),
        (DailyDivisorMethod.BY_22, 6, DailyDivisorMethod.BY_26),
        (DailyDivisorMethod.BY_HOURLY, None, DailyDivisorMethod.BY_HOURLY),
        (DailyDivisorMethod.BY_HOURLY, 6, DailyDivisorMethod.BY_26),
        (DailyDivisorMethod.BY_30, 6, DailyDivisorMethod.BY_30),
    ],
)
def test_the_days_a_month_without_pay_covers(
    method: DailyDivisorMethod | None,
    week_days: int | None,
    expected: DailyDivisorMethod,
) -> None:
    """The days of the divisor, the Saturdays of a six-day week, all with 30."""
    assert month_method(method, week_days) is expected


def test_july_at_a_twenty_second() -> None:
    """23 weekdays: 21 days off deduct 20 quotas, 22 deduct 21, 23 all."""
    limits = [deduction_limit(_D(22), _D(1), left, 23) for left in (2, 1, 0)]
    assert limits == [_D(20), _D(21), _D(22)]
    assert deduction_limit(_D(22), _D(1), 12, 23) == _D(11)
    assert deduction_limit(_D(22), _D(1), 11, 23) == _D(11)


@pytest.mark.parametrize(
    ("left", "month", "out", "limit"),
    [
        pytest.param(20, 20, 3, 8, id="part-of-the-half-left"),
        pytest.param(11, 12, 11, 0, id="half-used-up"),
        pytest.param(7, 12, 11, 4, id="days-worked-kept"),
        pytest.param(5, 5, 18, 0, id="more-than-half-out"),
        pytest.param(0, 12, 11, 11, id="none-left"),
    ],
)
def test_the_days_out_of_the_employment_take_their_part_of_the_half(
    left: int, month: int, out: int, limit: int
) -> None:
    """23 weekdays, half 11: three before the hire leave eight to deduct whole.

    The pay is 22 quotas less the days out, one a day worked at least.
    """
    pay = _D(max(22 - out, min(month, 11)))

    assert deduction_limit(pay, _D(1), left, month, out) == _D(limit)


def test_the_shares_add_up_to_the_total() -> None:
    """100.00 by thirds: the first of the heaviest takes the cent."""
    assert shares(_D("100.00"), (_D(1), _D(1), _D(1))) == (
        _D("33.34"),
        _D("33.33"),
        _D("33.33"),
    )
    assert shares(_D("10.00"), (_D(1), _D(3))) == (_D("2.50"), _D("7.50"))


@pytest.mark.parametrize(
    ("first", "last", "stated", "six"),
    [
        (date(2026, 7, 6), date(2026, 7, 10), 5, 6),
        (date(2026, 7, 6), date(2026, 7, 11), 5, 6),
        (date(2026, 7, 6), date(2026, 7, 12), 5, 6),
        (date(2026, 7, 6), date(2026, 7, 12), 6, None),
        (date(2026, 7, 6), date(2026, 7, 17), 10, 12),
        (date(2026, 7, 6), date(2026, 7, 13), 6, 7),
        (date(2026, 7, 6), date(2026, 7, 9), 4, None),
        (date(2026, 7, 7), date(2026, 7, 13), 5, None),
        (date(2026, 7, 6), date(2026, 7, 10), None, None),
    ],
)
def test_a_week_counted_as_five(
    first: date, last: date, stated: int | None, six: int | None
) -> None:
    """A whole Monday to Friday stated as five is six Mondays to Saturdays.

    A week with six days stated, a week cut short, one running from Tuesday
    to Monday and an absence of hours are none.
    """
    event = AbsenceEvent(first, _D(40), end_date=last, working_days=stated)
    assert week_of_five(event, _JULY[-1]) == six


def test_a_saturday_after_the_month_is_not_of_the_run() -> None:
    """27 to 31 July 2026: the Saturday is 1 August, nothing is missing."""
    week = AbsenceEvent(
        date(2026, 7, 27), _D(40), end_date=date(2026, 7, 31), working_days=5
    )
    assert week_of_five(week, _JULY[-1]) is None
    assert week_of_five(week, date(2026, 8, 1)) == 6


@pytest.mark.parametrize(
    ("left", "per_day", "quotas"),
    [(10, False, 10), (10, True, 1), (1, True, 1), (0, True, 0), (0, False, 0)],
)
def test_the_clause_leaves_one_quota_for_a_day_to_pay(
    left: int, per_day: bool, quotas: int
) -> None:
    """One quota for any number of days under the clause, none without a day."""
    assert paid_quotas(left, per_day=per_day) == quotas
