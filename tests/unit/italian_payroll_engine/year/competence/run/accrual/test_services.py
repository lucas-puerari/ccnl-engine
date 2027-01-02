"""Weights of extra-month accruals in a competence-year plan."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.calendar.models import WorkCalendar
from italian_payroll_engine.compensation.accrual_comparison.models import (
    AccrualComparison,
)
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.leave_share.rules import LeaveShare
from italian_payroll_engine.extra_month.models import MonthAccrualRule
from italian_payroll_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)
from italian_payroll_engine.inputs import (
    EmploymentChange,
    EmploymentPeriod,
    WeeklyHours,
    WorkPattern,
)
from italian_payroll_engine.year.competence.run.accrual.services import PlanRatei
from italian_payroll_engine.year.competence.run.services import plan_year
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)

_THIRTEENTH = ExtraMonthSchedule(ExtraMonthKind.THIRTEENTH, "thirteenth", 12)


def test_rateo_uses_recorded_weight_for_first_half_year() -> None:
    """Six recorded ratei weigh three; the six later ones weigh six."""
    employment = commercio_l4()
    plan = year(employment)
    planned = plan_year(plan, WorkCalendar(year=2026))
    window = ExtraMonthWindow(
        _THIRTEENTH.kind, 2026, date(2026, 6, 30), Decimal(6), weighted=Decimal(3)
    )
    state = PeriodState.zero()
    state = replace(
        state, accrual=replace(state.accrual, extra_month_windows=(window,))
    )
    expected = Decimal(9) / Decimal(12)
    assert (
        PlanRatei(plan, planned, employment, state).rateo(_THIRTEENTH, 2026).scale
        == expected
    )


def test_rateo_values_unknown_prior_weight_at_paying_hours() -> None:
    """Two unknown ratei at half time add one to two recorded weighted ratei."""
    employment = replace(commercio_l4(), weekly_hours=WeeklyHours(Decimal(20)))
    plan = year(employment)
    planned = plan_year(plan, WorkCalendar(year=2026))
    window = ExtraMonthWindow(
        _THIRTEENTH.kind,
        2026,
        date(2026, 6, 30),
        Decimal(6),
        weighted=Decimal(2),
        unweighted=Decimal(2),
    )
    state = PeriodState.zero()
    state = replace(
        state, accrual=replace(state.accrual, extra_month_windows=(window,))
    )
    expected = Decimal(1)  # (2 + 2/2 + 6/2) / (12/2)
    assert (
        PlanRatei(plan, planned, employment, state).rateo(_THIRTEENTH, 2026).scale
        == expected
    )


def test_thirteenth_reduced_pay_reduces_one_day_of_a_month() -> None:
    """A half-paid January day loses half of one thirty-first of a rateo."""
    employment = commercio_l4()
    plan = year(employment)
    planned = replace(
        plan_year(plan, WorkCalendar(year=2026)),
        reduced_pay_days={date(2026, 1, 5): Decimal("0.5")},
    )
    expected = (Decimal(12) - Decimal("0.5") / Decimal(31)) / Decimal(12)
    assert (
        PlanRatei(plan, planned, employment, None).rateo(_THIRTEENTH, 2026).scale
        == expected
    )


def test_fourteenth_ignores_thirteenth_reduced_pay_days() -> None:
    """A reduced-pay day affects the thirteenth, not the fourteenth."""
    employment = commercio_l4()
    plan = year(employment)
    planned = replace(
        plan_year(plan, WorkCalendar(year=2026)),
        reduced_pay_days={date(2026, 1, 5): Decimal("0.5")},
    )
    schedule = ExtraMonthSchedule(ExtraMonthKind.FOURTEENTH, "fourteenth", 6)
    assert PlanRatei(plan, planned, employment, None).rateo(
        schedule, 2026
    ).scale == Decimal(1)


def test_settlement_uses_recorded_weight() -> None:
    """Six recorded ratei weigh three and the six remaining ones weigh six."""
    employment = commercio_l4()
    plan = year(employment)
    planned = plan_year(plan, WorkCalendar(year=2026))
    window = ExtraMonthWindow(
        _THIRTEENTH.kind, 2026, date(2026, 6, 30), Decimal(6), weighted=Decimal(3)
    )
    state = PeriodState.zero()
    state = replace(
        state, accrual=replace(state.accrual, extra_month_windows=(window,))
    )
    settled = ExtraMonthAccrual.of(_THIRTEENTH, 2026, employment.employment_period)
    assert PlanRatei(plan, planned, employment, state).settlement(
        settled
    ).scale == Decimal(9) / Decimal(12)


def test_settlement_values_unknown_weight_at_paying_hours() -> None:
    """Two unknown ratei are valued at half time, not full time."""
    employment = replace(commercio_l4(), weekly_hours=WeeklyHours(Decimal(20)))
    plan = year(employment)
    planned = plan_year(plan, WorkCalendar(year=2026))
    window = ExtraMonthWindow(
        _THIRTEENTH.kind,
        2026,
        date(2026, 6, 30),
        Decimal(6),
        weighted=Decimal(2),
        unweighted=Decimal(2),
    )
    state = PeriodState.zero()
    state = replace(
        state, accrual=replace(state.accrual, extra_month_windows=(window,))
    )
    settled = ExtraMonthAccrual.of(_THIRTEENTH, 2026, employment.employment_period)
    assert PlanRatei(plan, planned, employment, state).settlement(
        settled
    ).scale == Decimal(1)


def test_maternity_leave_alone_qualifies_one_month() -> None:
    """January pays one fifth and each of the other eleven months pays whole."""
    employment = commercio_l4()
    plan = year(employment)
    january = frozenset(date(2026, 1, 1) + timedelta(days=n) for n in range(31))
    planned = replace(
        plan_year(plan, WorkCalendar(year=2026)),
        leave_share=LeaveShare(january, Decimal("0.2")),
    )
    expected = Decimal("11.2") / Decimal(12)
    assert (
        PlanRatei(plan, planned, employment, None).rateo(_THIRTEENTH, 2026).scale
        == expected
    )


def test_changed_hours_weight_each_month() -> None:
    """Six full-time and six half-time months weigh nine at full-time pay."""
    employment = commercio_l4()
    plan = year(
        employment,
        changes=(
            EmploymentChange(date(2026, 7, 1), weekly_hours=WeeklyHours(Decimal(20))),
        ),
    )
    planned = plan_year(plan, WorkCalendar(year=2026))
    assert PlanRatei(plan, planned, employment, None).rateo(
        _THIRTEENTH, 2026
    ).scale == Decimal(9) / Decimal(12)


@pytest.mark.parametrize("settlement", [False, True], ids=["rateo", "settlement"])
def test_kind_specific_days_are_used_to_value_leave(*, settlement: bool) -> None:
    """Ten suspended and eleven maternity days leave too few other days."""
    employment = commercio_l4()
    plan = year(employment)
    january = [date(2026, 1, 1) + timedelta(days=n) for n in range(31)]
    planned = replace(
        plan_year(plan, WorkCalendar(year=2026)),
        kind_days={_THIRTEENTH.kind: frozenset(january[:10])},
        leave_share=LeaveShare(frozenset(january[10:21]), Decimal("0.2")),
    )
    ratei = PlanRatei(plan, planned, employment, None)
    expected = Decimal("11.2") / Decimal(12)
    if settlement:
        settled = ExtraMonthAccrual.of(
            _THIRTEENTH,
            2026,
            employment.employment_period,
            non_accruing_days=frozenset(january[:10]),
        )
        accrual = ratei.settlement(settled)
    else:
        accrual = ratei.rateo(_THIRTEENTH, 2026)
    assert accrual.scale == expected


def test_paying_hours_different_from_every_timeline_ratio() -> None:
    """Six whole and six three-quarter months are paid at half time."""
    employment = commercio_l4()
    plan = year(
        employment,
        changes=(
            EmploymentChange(date(2026, 7, 1), weekly_hours=WeeklyHours(Decimal(30))),
        ),
    )
    paying = replace(employment, weekly_hours=WeeklyHours(Decimal(20)))
    planned = plan_year(plan, WorkCalendar(year=2026))
    assert PlanRatei(plan, planned, paying, None).rateo(
        _THIRTEENTH, 2026
    ).scale == Decimal("1.75")


@pytest.mark.parametrize("common", [True, False], ids=["every-month", "one-kind"])
def test_settlement_weights_service_days_before_termination(*, common: bool) -> None:
    """Twenty-nine half-time January days and fifteen full-time February days."""
    employment = replace(
        commercio_l4(EmploymentPeriod(date(2026, 1, 1), date(2026, 2, 15))),
        weekly_hours=WeeklyHours(Decimal(20)),
    )
    plan = year(
        employment,
        changes=(
            EmploymentChange(date(2026, 2, 1), weekly_hours=WeeklyHours(Decimal(40))),
        ),
    )
    rule = MonthAccrualRule(comparison=AccrualComparison.SERVICE_DAYS_365)
    suspended = frozenset({date(2026, 1, 1), date(2026, 1, 2)})
    planned = replace(
        plan_year(plan, WorkCalendar(year=2026), accrual_rule=rule),
        non_accruing=suspended if common else frozenset(),
        kind_days={} if common else {_THIRTEENTH.kind: suspended},
    )
    settled = ExtraMonthAccrual.of(
        _THIRTEENTH,
        2026,
        employment.employment_period,
        non_accruing_days=suspended,
        rule=rule,
    )
    paying = replace(employment, weekly_hours=WeeklyHours(Decimal(40)))
    expected = Decimal("29.5") / Decimal(44)
    actual = PlanRatei(plan, planned, paying, None).settlement(settled).scale
    assert abs(actual - expected) < Decimal("1e-25")


def test_settlement_counts_only_days_before_end_of_employment() -> None:
    """A half-time January only makes up half of the two qualified months."""
    employment = commercio_l4(EmploymentPeriod(date(2026, 1, 1), date(2026, 2, 20)))
    plan = year(
        employment,
        changes=(
            EmploymentChange(date(2026, 2, 1), weekly_hours=WeeklyHours(Decimal(20))),
        ),
    )
    planned = plan_year(plan, WorkCalendar(year=2026))
    settled = ExtraMonthAccrual.of(_THIRTEENTH, 2026, employment.employment_period)
    assert PlanRatei(plan, planned, employment, None).settlement(
        settled
    ).scale == Decimal("0.75")


def test_settlement_excludes_idle_months_from_weight() -> None:
    """An idle February does not dilute January's full-time rateo."""
    pattern = WorkPattern(months=frozenset({1, 3}))
    employment = replace(
        commercio_l4(EmploymentPeriod(date(2026, 1, 1), date(2026, 3, 20))),
        work_pattern=pattern,
    )
    plan = year(
        employment,
        changes=(
            EmploymentChange(date(2026, 3, 1), weekly_hours=WeeklyHours(Decimal(20))),
        ),
    )
    planned = plan_year(plan, WorkCalendar(year=2026))
    settled = ExtraMonthAccrual.of(
        _THIRTEENTH, 2026, employment.employment_period, pattern=pattern
    )
    paying = plan.timeline[-1][1]
    expected = (Decimal(1) + Decimal("0.5")) / (2 * Decimal("0.5"))
    assert PlanRatei(plan, planned, paying, None).settlement(settled).scale == expected


def test_rateo_counts_only_months_qualifying_under_the_year_plan() -> None:
    """Only January and April reach 20 days; April's absence is unresolved."""
    employment = replace(
        commercio_l4(EmploymentPeriod(date(2026, 1, 1), date(2026, 4, 30))),
        work_pattern=WorkPattern(months=frozenset(range(1, 13)) - {2}),
    )
    plan = year(employment)
    planned = replace(
        plan_year(
            plan, WorkCalendar(year=2026), accrual_rule=MonthAccrualRule(min_days=20)
        ),
        # March has 18 accruing days; April would have 17 if suspended.
        kind_days={_THIRTEENTH.kind: frozenset(date(2026, 3, n) for n in range(1, 14))},
        unknown_accrual=frozenset(date(2026, 4, n) for n in range(1, 14)),
    )
    accrual = PlanRatei(plan, planned, employment, None).rateo(_THIRTEENTH, 2026)
    assert accrual.months == 2
    assert accrual.undetermined
