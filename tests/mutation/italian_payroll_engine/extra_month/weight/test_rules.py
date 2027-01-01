"""The weight of the ratei of a window, month by month."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.compensation.models import AccrualComparison
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.models import MonthAccrualRule
from italian_payroll_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)
from italian_payroll_engine.extra_month.weight.rules import WindowWeight, window_weight

if TYPE_CHECKING:
    from collections.abc import Callable

_SCHEDULE = ExtraMonthSchedule(
    kind=ExtraMonthKind.THIRTEENTH,
    name="thirteenth",
    payment_month=12,
    accrual_window_start_month=1,
)
_FULL, _HALF = Decimal(1), Decimal("0.5")
#: Full time to June, half time from July.
_JULY = ((date.min, _FULL), (date(2026, 7, 1), _HALF))


def _year(outside: frozenset[date]) -> ExtraMonthAccrual:
    return ExtraMonthAccrual.of(_SCHEDULE, 2026, non_accruing_days=outside)


def _days(first: date, last: date) -> frozenset[date]:
    return frozenset(first + timedelta(days=n) for n in range((last - first).days + 1))


def test_six_months_full_and_six_half() -> None:
    """(6 x 1 + 6 x 0.5) = 9 over 12 ratei: 1.5 paid at half, 0.75 at full."""
    weight = window_weight(_year, _JULY)
    assert weight == WindowWeight(Decimal(12), Decimal(9))
    assert weight.scale(_HALF) == Decimal("1.5")
    assert weight.scale(_FULL) == Decimal("0.75")


def test_nothing_accrued_or_no_hours_scale_one() -> None:
    """A window with no rateo weighs nothing; a scale without hours is one."""
    every_day = _days(date(2026, 1, 1), date(2026, 12, 31))

    def nothing(outside: frozenset[date]) -> ExtraMonthAccrual:
        return _year(every_day | outside)

    assert window_weight(nothing, _JULY) == WindowWeight(Decimal(0), Decimal(0))
    assert WindowWeight(Decimal(0), Decimal(0)).scale(_HALF) == 1
    assert WindowWeight(Decimal(12), Decimal(9)).scale(Decimal(0)) == 1


def test_the_months_up_to_the_prior_day_keep_its_weight() -> None:
    """Six ratei weighing 6 to June, then six at half: 9."""
    prior = (date(2026, 6, 30), Decimal(6))
    assert window_weight(_year, ((date.min, _HALF),), prior).weighted == 9


def test_a_prior_day_before_the_window_counts_nothing() -> None:
    """A weight of the window before: every month at its own ratio."""
    prior = (date(2025, 12, 31), Decimal(99))
    assert window_weight(_year, _JULY, prior).weighted == 9


def test_a_prior_day_inside_a_month_counts_the_rest_of_it() -> None:
    """To 15 March weighs 2; 16-31 March (16 days) and April on at half."""
    prior = (date(2026, 3, 15), Decimal(2))
    weight = window_weight(_year, ((date.min, _HALF),), prior)
    assert weight.weighted == Decimal(2) + Decimal(10) * _HALF


def test_each_month_takes_its_share() -> None:
    """July and August at a fifth: 10 whole months and 2 x 0.2."""
    shared = {7, 8}

    def share(month: ExtraMonthAccrual, others: frozenset[date]) -> Decimal:
        counted = _days(date(2026, 1, 1), date(2026, 12, 31)) - others
        months = {d.month for d in counted}
        assert len(months) == 1
        assert month.accrued == 1
        return Decimal("0.2") if months <= shared else Decimal(1)

    weight = window_weight(_year, ((date.min, _FULL),), share=share)
    assert weight.weighted == Decimal(10) + Decimal("0.4")


def test_a_month_that_accrues_nothing_is_not_shared() -> None:
    """February suspended: eleven ratei, and its share is never asked."""
    february = _days(date(2026, 2, 1), date(2026, 2, 28))

    def suspended(outside: frozenset[date]) -> ExtraMonthAccrual:
        return _year(february | outside)

    def share(month: ExtraMonthAccrual, _others: frozenset[date]) -> Decimal:
        if not month.accrued:
            pytest.fail("a month without ratei has no share")
        return Decimal(1)

    weight = window_weight(suspended, ((date.min, _FULL),), share=share)
    assert weight == WindowWeight(Decimal(11), Decimal(11))


def test_the_end_of_the_employment_ends_the_months() -> None:
    """Employed to 31 March, half time from 16 March: March by its days."""

    def ended(outside: frozenset[date]) -> ExtraMonthAccrual:
        return ExtraMonthAccrual.of(
            _SCHEDULE,
            2026,
            EmploymentPeriod(date(2026, 1, 1), date(2026, 3, 31)),
            non_accruing_days=outside,
        )

    ratios = ((date.min, _FULL), (date(2026, 3, 16), _HALF))
    weight = window_weight(ended, ratios)
    march = (Decimal(15) + Decimal(16) * _HALF) / Decimal(31)
    assert weight == WindowWeight(Decimal(3), Decimal(2) + march)


#: A window from 10 January to 20 March: 22, 28 and 20 days, 70 in all.
_FIRST, _LAST = date(2026, 1, 10), date(2026, 3, 20)


def _cumulating(outside: frozenset[date]) -> ExtraMonthAccrual:
    """Accrue one rateo in January, none in February and March, two together.

    Returns:
        The ratei of the days of the window not ``outside``: the days of
        February and March make one rateo only when summed.
    """
    months = {d.month for d in _days(_FIRST, _LAST) - outside}
    accrued = Decimal(1 in months) + Decimal({2, 3} <= months)
    window = SimpleNamespace(start=_FIRST, end=_LAST)
    found = SimpleNamespace(accrued=accrued, window=window, ended_on=None)
    return cast("ExtraMonthAccrual", found)


def test_the_cumulated_rateo_weighs_as_the_days_of_the_window() -> None:
    """January 1; the other rateo at (22 + 28 + 20 x 0.5) / 70 = 6/7."""
    ratios = ((date.min, _FULL), (date(2026, 3, 1), _HALF))

    weight = window_weight(_cumulating, ratios)

    assert weight == WindowWeight(Decimal(2), 1 + Decimal(60) / Decimal(70))


def test_the_share_of_a_month_is_in_the_cumulated_rateo() -> None:
    """January at 0.2: 0.2 + (22 x 0.2 + 48) / 70."""
    weight = window_weight(
        _cumulating, ((date.min, _FULL),), share=lambda _month, _others: Decimal("0.2")
    )

    assert weight.weighted == Decimal("0.2") + Decimal("52.4") / Decimal(70)


def test_the_cumulated_rateo_is_left_beside_a_prior_weight() -> None:
    """January is in the prior 0.75; the rateo of the other days is whole."""
    prior = (date(2026, 1, 31), Decimal("0.75"))

    weight = window_weight(_cumulating, ((date.min, _FULL),), prior)

    assert weight.weighted == Decimal("1.75")


def test_a_prior_of_the_first_day_of_the_window_counts() -> None:
    """The state of 10 January keeps 0.1 and January still accrues."""
    prior = (_FIRST, Decimal("0.1"))

    weight = window_weight(_cumulating, ((date.min, _FULL),), prior)

    assert weight.weighted == Decimal("2.1")


def test_a_prior_day_before_the_last_of_a_month_counts_that_last_day() -> None:
    """To 30 March weighs 2: 31 March and the nine months after at half."""
    prior = (date(2026, 3, 30), Decimal(2))
    ratios = ((date.min, _FULL), (date(2026, 3, 1), _HALF))

    weight = window_weight(_year, ratios, prior)

    assert weight.weighted == Decimal(2) + 10 * _HALF


def _employed_to(
    end: date, rule: MonthAccrualRule | None = None
) -> Callable[[frozenset[date]], ExtraMonthAccrual]:
    def accrual_of(outside: frozenset[date]) -> ExtraMonthAccrual:
        employment = EmploymentPeriod(date(2026, 1, 1), end)
        if rule is None:
            return ExtraMonthAccrual.of(
                _SCHEDULE, 2026, employment, non_accruing_days=outside
            )
        return ExtraMonthAccrual.of(
            _SCHEDULE, 2026, employment, non_accruing_days=outside, rule=rule
        )

    return accrual_of


def test_hours_that_change_after_the_end_do_not_weigh() -> None:
    """Ended 20 March, half time from the 21st: three ratei at full time."""
    ratios = ((date.min, _FULL), (date(2026, 3, 21), _HALF))

    weight = window_weight(_employed_to(date(2026, 3, 20)), ratios)

    assert weight == WindowWeight(Decimal(3), Decimal(3))


def test_the_single_day_of_the_last_month_weighs_at_its_hours() -> None:
    """Days accrue 12/365: 90 at full time, 1 April at half."""
    rule = MonthAccrualRule(
        min_days=None, comparison=AccrualComparison.SERVICE_DAYS_365
    )
    ratios = ((date.min, _FULL), (date(2026, 4, 1), _HALF))

    weight = window_weight(_employed_to(date(2026, 4, 1), rule), ratios)

    assert round(weight.weighted, 10) == round(Decimal("90.5") * 12 / 365, 10)
