"""The INPS minimum counted on the days, or the hours, paid of a month.

INAIL circ. 25/2026 p. 7: the daily minimum "deve essere rapportato a mese e
moltiplicato per i giorni lavorativi mensili da retribuire"; 58.13 EUR a day
and 8.72 EUR an hour in 2026 (INPS circ. 6/2026).  A month with a benefit of
INPS or INAIL has no minimum (par. 1).  Every value is worked by hand.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.contribution.minimum_base.day.models import (
    WHOLE_MONTH,
    AbsentTime,
)
from italian_payroll_engine.contribution.minimum_base.models import (
    HourlyMinimum,
    MinimumBaseRule,
    MonthPosition,
)
from italian_payroll_engine.contribution.minimum_base.results import MinimumBaseReason
from italian_payroll_engine.contribution.minimum_base.rules import resolve_minimum_base
from italian_payroll_engine.employment.category.models import WorkerCategory

_D = Decimal
_RULE = MinimumBaseRule(
    daily=_D("58.13"),
    week_days=6,
    monthly_days=26,
    hourly=(HourlyMinimum(full_time_weekly_hours=_D(40), amount=_D("8.72")),),
)
_FULL_TIME = MonthPosition(month_pay=_D("1444.26"))
_PART_TIME = MonthPosition(
    month_pay=_D("722.14"), weekly_hours=_D(20), full_time_weekly_hours=_D(40)
)
_FROM_16_MARCH = (date(2026, 3, 16), date(2026, 3, 31))


@pytest.mark.parametrize(
    ("days", "base"), [(1, "1453.25"), (6, "1162.60"), (8, "1046.34")]
)
def test_absent_days_leave_the_month_of_26(days: int, base: str) -> None:
    """25 x 58.13 = 1,453.25; 20 x 58.13 = 1,162.60; 18 x 58.13 = 1,046.34."""
    position = replace(_FULL_TIME, absent=AbsentTime(days, days, _D(8) * days))
    minimum = resolve_minimum_base(_RULE, _D("1000.00"), position)

    assert minimum.base == _D(base)
    assert (minimum.days, minimum.hours) == (26 - days, None)
    assert minimum.bound == _D("1511.38")


def test_absences_never_count_below_zero() -> None:
    """27 days absent in a month of 26: zero, not one day less."""
    position = replace(_FULL_TIME, absent=AbsentTime(27, 27, _D(216)))
    minimum = resolve_minimum_base(_RULE, _D("10.00"), position)

    assert (minimum.minimum, minimum.days) == (_D(0), None)
    assert minimum.reason is MinimumBaseReason.ABOVE_MINIMUM


def test_a_month_without_any_day_to_pay_has_no_minimum() -> None:
    """February 2026 has 24 days, Sundays apart: not 26 - 24 = 2 days."""
    position = replace(_FULL_TIME, absent=AbsentTime(WHOLE_MONTH, WHOLE_MONTH, _D(160)))
    minimum = resolve_minimum_base(_RULE, _D(0), position)

    assert (minimum.base, minimum.minimum) == (_D(0), _D(0))


def test_hire_and_absence_in_one_month() -> None:
    """14 days from 16 to 31 March less one absent: 13 x 58.13 = 755.69."""
    position = replace(_FULL_TIME, span=_FROM_16_MARCH, absent=AbsentTime(1, 1, _D(8)))
    minimum = resolve_minimum_base(_RULE, _D("690.00"), position)

    assert (minimum.base, minimum.days) == (_D("755.69"), 13)


def test_part_time_takes_off_the_absent_hours() -> None:
    """20 x 26 / 6 = 86.67 hours less 4: 8.72 x 82.6667 = 720.85."""
    position = replace(_PART_TIME, absent=AbsentTime(0, 0, _D(4)))
    minimum = resolve_minimum_base(_RULE, _D("694.37"), position)

    assert minimum.base == _D("720.85")
    assert (minimum.days, minimum.hours) == (None, _D("82.67"))


@pytest.mark.parametrize(
    "absent",
    [AbsentTime(6, 6, _D(90)), AbsentTime(WHOLE_MONTH, WHOLE_MONTH, _D(80))],
)
def test_part_time_without_hours_to_pay(absent: AbsentTime) -> None:
    """More hours than the month, or no day left: no minimum."""
    position = replace(_PART_TIME, absent=absent)
    minimum = resolve_minimum_base(_RULE, _D(0), position)

    assert (minimum.base, minimum.minimum) == (_D(0), _D(0))


def test_part_time_of_a_month_begun_is_undetermined() -> None:
    """The hours from 16 March: the calendar and the 26 days differ."""
    position = replace(_PART_TIME, span=_FROM_16_MARCH)
    minimum = resolve_minimum_base(_RULE, _D("300.00"), position)

    assert minimum.reason is MinimumBaseReason.PARTIAL_MONTH
    assert minimum.undetermined


def test_part_time_with_unread_hours_is_undetermined() -> None:
    """An absence paid in part does not say the hours without pay."""
    absent = AbsentTime(0, 1, None, MinimumBaseReason.ABSENCE_IN_MONTH)
    minimum = resolve_minimum_base(
        _RULE, _D("300.00"), replace(_PART_TIME, absent=absent)
    )

    assert minimum.reason is MinimumBaseReason.ABSENCE_IN_MONTH


_THREE_DAYS = AbsentTime(3, 4, _D(24), MinimumBaseReason.WEEK_PARTLY_ABSENT)


@pytest.mark.parametrize("actual", ["1415.38", "1336.99"])
def test_a_pay_above_every_count_is_contributed_as_it_is(actual: str) -> None:
    """1,600.00 less three days is 1,415.38; 23 x 58.13 = 1,336.99.

    Three days of a week of five leave 23 days or 22: both minima are below
    the pay, so the base is the same.
    """
    position = replace(_FULL_TIME, absent=_THREE_DAYS)
    minimum = resolve_minimum_base(_RULE, _D(actual), position)

    assert minimum.reason is MinimumBaseReason.ABOVE_MINIMUM
    assert (minimum.base, minimum.minimum) == (_D(actual), _D("1336.99"))
    assert (minimum.days, minimum.counts) == (None, ())


@pytest.mark.parametrize(
    ("actual", "end", "bases"),
    [
        ("1336.98", "0", ("1336.99", "1336.98")),
        ("1200.00", "0", ("1336.99", "1278.86")),
        ("1300.00", "100.00", ("1436.99", "1378.86")),
    ],
    ids=["between", "below", "with-ratei"],
)
def test_counts_of_different_bases_are_undetermined(
    actual: str, end: str, bases: tuple[str, str]
) -> None:
    """23 x 58.13 = 1,336.99 or 22 x 58.13 = 1,278.86, the ratei on top."""
    position = replace(_FULL_TIME, absent=_THREE_DAYS, end_pay=_D(end))
    minimum = resolve_minimum_base(_RULE, _D(actual), position)

    assert minimum.reason is MinimumBaseReason.WEEK_PARTLY_ABSENT
    assert minimum.undetermined
    assert (minimum.base, minimum.minimum) == (_D(actual), None)
    assert minimum.counts == ((23, _D(bases[0])), (22, _D(bases[1])))


def test_two_counts_past_the_month_are_one() -> None:
    """Hired on 30 March: two days less two or less three leave none."""
    position = replace(
        _FULL_TIME,
        span=(date(2026, 3, 30), date(2026, 3, 31)),
        absent=AbsentTime(2, 3, _D(16), MinimumBaseReason.WEEK_PARTLY_ABSENT),
    )
    minimum = resolve_minimum_base(_RULE, _D(10), position)

    assert minimum.reason is MinimumBaseReason.ABOVE_MINIMUM


def test_a_part_timer_is_counted_on_the_hours_whatever_the_days() -> None:
    """86.67 hours less 12: 8.72 x 74.6667 = 651.09."""
    position = replace(_PART_TIME, absent=replace(_THREE_DAYS, hours=_D(12)))
    minimum = resolve_minimum_base(_RULE, _D("638.82"), position)

    assert minimum.reason is MinimumBaseReason.RAISED_TO_MINIMUM
    assert minimum.base == _D("651.09")


@pytest.mark.parametrize(
    "position",
    [
        replace(_FULL_TIME, benefit=True),
        replace(_FULL_TIME, benefit=True, absent=AbsentTime(1, 1, _D(8))),
        replace(_FULL_TIME, benefit=True, span=_FROM_16_MARCH),
        replace(_FULL_TIME, benefit=True, hourly=True),
        replace(_PART_TIME, benefit=True),
    ],
    ids=["alone", "absence", "hire", "hourly", "part-time"],
)
def test_a_benefit_wins_over_the_rest_of_the_month(position: MonthPosition) -> None:
    """INPS circ. 6/2026 par. 1: 600.00 is contributed as it is."""
    minimum = resolve_minimum_base(_RULE, _D("600.00"), position)

    assert minimum.reason is MinimumBaseReason.BENEFIT_PAID
    assert not minimum.undetermined
    assert (minimum.base, minimum.days) == (_D("600.00"), None)


def test_a_benefit_does_not_settle_an_adjustment() -> None:
    """The month was paid by another run: whether it had one is not known."""
    position = replace(_FULL_TIME, benefit=True, adds_to_month=True)
    minimum = resolve_minimum_base(_RULE, _D("100.00"), position)

    assert minimum.reason is MinimumBaseReason.PAY_ADDED_TO_MONTH


def test_a_benefit_of_a_worker_above_the_minimum_changes_nothing() -> None:
    """1,600.00 reaches 1,511.38: the reason stays the same as before."""
    position = replace(_FULL_TIME, benefit=True)
    minimum = resolve_minimum_base(_RULE, _D("1600.00"), position)

    assert minimum.reason is MinimumBaseReason.ABOVE_MINIMUM


def test_the_pay_of_the_end_stays_on_top_of_the_month() -> None:
    """1,867.33 with 474.19 at the end: 1,393.14 is raised to 1,511.38.

    1,511.38 + 474.19 = 1,985.57.
    """
    position = replace(_FULL_TIME, end_pay=_D("474.19"))
    minimum = resolve_minimum_base(_RULE, _D("1867.33"), position)

    assert minimum.reason is MinimumBaseReason.RAISED_TO_MINIMUM
    assert (minimum.minimum, minimum.base) == (_D("1985.57"),) * 2
    assert (minimum.actual, minimum.compared) == (_D("1867.33"), _D("1393.14"))
    assert (minimum.end_pay, minimum.days) == (_D("474.19"), None)


def test_the_pay_of_the_end_on_a_run_of_its_own() -> None:
    """474.19 of ratei after the regular run: contributed as they are."""
    position = replace(_FULL_TIME, adds_to_month=True, end_pay=_D("474.19"))
    minimum = resolve_minimum_base(_RULE, _D("474.19"), position)

    assert minimum.reason is MinimumBaseReason.EXTRA_MONTH
    assert (minimum.base, minimum.undetermined) == (_D("474.19"), False)


def test_other_pay_beside_the_end_is_undetermined() -> None:
    """25.81 more are pay added to the month of the regular run."""
    position = replace(_FULL_TIME, adds_to_month=True, end_pay=_D("474.19"))
    minimum = resolve_minimum_base(_RULE, _D("500.00"), position)

    assert minimum.reason is MinimumBaseReason.PAY_ADDED_TO_MONTH


def test_an_adjustment_that_pays_nothing_is_undetermined() -> None:
    """No pay at the end either: the month of another run stays open."""
    position = replace(_FULL_TIME, adds_to_month=True)
    minimum = resolve_minimum_base(_RULE, _D(0), position)

    assert minimum.reason is MinimumBaseReason.PAY_ADDED_TO_MONTH


def test_daily_paid_operaio_keeps_the_pay_of_the_end_on_top() -> None:
    """20 days x 58.13 = 1,162.60, with 100.00 of ratei: 1,262.60."""
    rule = _RULE.model_copy(
        update={"daily_paid_categories": frozenset({WorkerCategory.OPERAIO})}
    )
    position = MonthPosition(
        month_pay=_D("1000.00"),
        hourly=True,
        category=WorkerCategory.OPERAIO,
        presence_days=20,
        end_pay=_D("100.00"),
    )
    minimum = resolve_minimum_base(rule, _D("1100.00"), position)

    assert minimum.base == _D("1262.60")
    assert minimum.compared == _D("1000.00")
