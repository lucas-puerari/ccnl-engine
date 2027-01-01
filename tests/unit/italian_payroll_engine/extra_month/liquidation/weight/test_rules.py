"""The scale that pays liquidated ratei at the hours they matured."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine.compensation.models import AccrualComparison
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.days.rules import absence_days
from italian_payroll_engine.extra_month.leave_share.rules import LeaveShare
from italian_payroll_engine.extra_month.liquidation.weight.rules import (
    hours_scale,
    weighted_settlements,
)
from italian_payroll_engine.extra_month.models import MonthAccrualRule
from italian_payroll_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)
from italian_payroll_engine.inputs import EmploymentPeriod, PeriodState
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId

_SCHEDULE = ExtraMonthSchedule(
    kind=ExtraMonthKind.THIRTEENTH,
    name="thirteenth",
    payment_month=12,
    accrual_window_start_month=1,
)
_YEAR = ExtraMonthAccrual.of(_SCHEDULE, 2026)
_HALF = Decimal("0.5")


def _every_day() -> frozenset[date]:
    return frozenset(
        date.fromordinal(day)
        for day in range(date(2026, 1, 1).toordinal(), date(2027, 1, 1).toordinal())
    )


def test_the_months_after_the_state_take_the_run_s_hours() -> None:
    """Six ratei weighing 6 at full time, six more at half: 9 over 6."""
    prior = (date(2026, 6, 30), Decimal(6))
    assert hours_scale(_YEAR, frozenset(), prior, _HALF) == Decimal(9) / 6


def test_no_weight_no_rateo_or_no_hours_is_one() -> None:
    """Nothing to weigh: the ratei are paid at the run's hours."""
    nothing = ExtraMonthAccrual.of(_SCHEDULE, 2026, non_accruing_days=frozenset())
    assert hours_scale(_YEAR, frozenset(), None, _HALF) == 1
    assert (
        hours_scale(_YEAR, frozenset(), (date(2026, 6, 30), Decimal(6)), Decimal(0))
        == 1
    )
    assert nothing.accrued == 12


def test_a_weight_recorded_before_the_window_counts_nothing() -> None:
    """A state of the year before: every rateo at the run's hours."""
    prior = (date(2025, 12, 31), Decimal(12))
    assert hours_scale(_YEAR, frozenset(), prior, _HALF) == 1


_TREDICESIMA = ExtraMonthSchedule(ExtraMonthKind.THIRTEENTH, "tredicesima", 12)
_NONE = frozenset[date]()
_ONE = Decimal(1)


def _year() -> ExtraMonthAccrual:
    return ExtraMonthAccrual.of(_TREDICESIMA, 2026)


def test_the_months_after_the_state_weigh_at_the_ratio_of_the_run() -> None:
    """Weight 3 to June, six months at full time: 9 over 12."""
    prior = (date(2026, 6, 30), Decimal(3))
    assert hours_scale(_year(), _NONE, prior, _ONE) == Decimal("0.75")


def test_ratei_all_liquidated_keep_the_run_hours() -> None:
    """No rateo left: the factor is 1, whatever the window counts."""
    prior = (date(2026, 6, 30), Decimal(3))
    empty = replace(_year(), months=0)
    assert hours_scale(empty, _NONE, prior, _ONE) == _ONE


def test_a_leave_month_after_the_state_is_paid_at_its_share() -> None:
    """Weight 6 to June, July on leave at 20%, five months whole: 11.2 / 12."""
    july = absence_days(date(2026, 7, 1), date(2026, 7, 31))
    prior = (date(2026, 6, 30), Decimal(6))
    leave = (LeaveShare(july, Decimal("0.2")), None)
    scale = hours_scale(_year(), _NONE, prior, _ONE, leave)
    assert scale == Decimal("11.2") / 12


def test_a_day_based_rateo_stops_at_the_end_of_the_employment() -> None:
    """Days over 30, ended 15 March: January, February and 0.5 of March.

    January's weight is 0.5 (half time); February and March add 1.5 at full
    time: 2 over 2.5 ratei.
    """
    rule = MonthAccrualRule(min_days=None, comparison=AccrualComparison.DAYS_360)
    accrual = ExtraMonthAccrual.of(
        _TREDICESIMA,
        2026,
        EmploymentPeriod(date(2020, 1, 1), date(2026, 3, 15)),
        rule=rule,
    )
    assert accrual.accrued == Decimal("2.5")
    prior = (date(2026, 1, 31), Decimal("0.5"))
    assert hours_scale(accrual, _NONE, prior, _ONE) == Decimal("0.8")


def _settled(weighted: str, pattern: WorkPattern | None = None) -> ExtraMonthAccrual:
    window = ExtraMonthWindow(
        ExtraMonthKind.THIRTEENTH,
        2026,
        date(2026, 6, 30),
        Decimal(6),
        weighted=Decimal(weighted),
    )
    state = PeriodState.zero()
    state = replace(
        state, accrual=replace(state.accrual, extra_month_windows=(window,))
    )
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=12),
        payment_date=date(2026, 12, 28),
        ccnl_id="commercio-confcommercio",
        level_code="4",
        opening_state=state,
        work_pattern=pattern,
    )
    accrual = ExtraMonthAccrual.of(_TREDICESIMA, 2026, pattern=pattern)
    (settled,) = weighted_settlements((accrual,), request, lambda _: _NONE)
    return settled


def test_a_liquidation_takes_the_weight_the_state_records() -> None:
    """Weight 3 to June, six full months after: 9 over 12."""
    assert _settled("3").scale == Decimal("0.75")


def test_the_months_not_worked_are_left_out_of_a_liquidation() -> None:
    """August off: weight 2.5 plus five months over 11 ratei."""
    pattern = WorkPattern(months=frozenset(range(1, 13)) - {8})
    assert _settled("2.5", pattern).scale == Decimal("7.5") / 11
