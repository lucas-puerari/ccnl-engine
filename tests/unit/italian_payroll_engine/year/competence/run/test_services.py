"""The facts carried from a competence-year plan to its runs."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest

from italian_payroll_engine.absence.insured.inputs import MaternityLeaveEvent
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.calendar.models import WorkCalendar
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.calendar.services import standard_calendar
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.balance.rules import with_weighted_balance
from italian_payroll_engine.extra_month.models import MonthAccrualRule
from italian_payroll_engine.extra_month.qualification.services import (
    non_accruing_days,
    termination_settlements,
)
from italian_payroll_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.request.opening_state.services import (
    with_other_employers,
)
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.sickness.cumulation.worker.models import worker_facts
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant
from italian_payroll_engine.year.competence.run import services
from italian_payroll_engine.year.competence.run.accrual.services import PlanRatei
from italian_payroll_engine.year.competence.run.validators import (
    reject_facts_of_unpaid_runs,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    RESIDENT_ALGHERO,
    commercio_l4,
    year,
)

_CALENDAR = WorkCalendar(year=2026)
_MODULE = "italian_payroll_engine.year.competence.run.services."


def test_year_passes_worker_facts_to_sickness_variant() -> None:
    """The worker's category, contract, level and roles select the clause."""
    plan = year(commercio_l4())
    contract = load_ccnl("commercio-confcommercio")
    with patch(
        _MODULE + "with_sickness_variant", wraps=with_sickness_variant
    ) as variant:
        services.plan_year(plan, _CALENDAR, ccnl=contract)
    variant.assert_called_once_with(
        contract,
        plan.employment.category,
        plan.employment.contract_type,
        plan.employment.level_code,
        plan.employment.roles,
    )


def test_year_passes_absence_inputs_to_qualification() -> None:
    """The qualification uses the worker and the contractual sickness rules."""
    plan = year(commercio_l4())
    contract = load_ccnl("commercio-confcommercio")
    with patch(_MODULE + "non_accruing_days", wraps=non_accruing_days) as days:
        services.plan_year(plan, _CALENDAR, ccnl=contract)
    args = days.call_args.args
    assert args[0] == ()
    assert args[1] is not None
    assert args[2] == worker_facts(plan.employment, load_national_holidays())
    assert args[3] == ()


def test_year_passes_rule_and_pattern_to_settlements() -> None:
    """Termination settlements use the year rule, unknown days and work pattern."""
    plan = year(commercio_l4())
    rule = MonthAccrualRule(min_days=20)
    with patch(
        _MODULE + "termination_settlements", wraps=termination_settlements
    ) as settlements:
        result = services.plan_year(plan, _CALENDAR, accrual_rule=rule)
    assert result.accrual_rule == rule
    args, kwargs = settlements.call_args
    assert args[3] == result.accrual_rule
    assert args[4] == result.unknown_accrual
    assert kwargs["pattern"] == plan.employment.work_pattern


def test_year_without_contract_has_empty_reduced_pay_days() -> None:
    """Without a contract there are no contractual reduced-pay shares."""
    assert services.plan_year(year(commercio_l4()), _CALENDAR).reduced_pay_days == {}


def test_regular_run_carries_planned_payments_and_accrual_days() -> None:
    """The request retains the future payments and the year accrual context."""
    plan = year(commercio_l4())
    year_plan = services.plan_year(plan, _CALENDAR)
    run = PayrollRun.regular(2026, 1)
    payment = PaymentId(run.identifier, date(2026, 1, 28))
    future = (PaymentId(PayrollRun.regular(2026, 2).identifier, date(2026, 2, 28)),)
    request = services.run_request(
        plan, year_plan, run, payment, PeriodState.zero(), None, planned_payments=future
    )
    assert request.planned_payments == future
    assert request.plan_accrual_days is not None
    assert request.month_segments is not None
    assert request.extra_month_settlements == ()


def test_extra_month_run_receives_its_year_accrual() -> None:
    """A December thirteenth is counted over the employment year."""
    schedule = ExtraMonthSchedule(ExtraMonthKind.THIRTEENTH, "thirteenth", 12)
    calendar = WorkCalendar(year=2026, extra_months=(schedule,))
    plan = year(commercio_l4())
    year_plan = services.plan_year(plan, calendar)
    run = next(r for r in year_plan.schedule.runs if r.run_kind == "thirteenth")
    payment = PaymentId(run.identifier, date(2026, 12, 28))
    request = services.run_request(
        plan, year_plan, run, payment, PeriodState.zero(), None
    )
    assert request.extra_month_accrual is not None


def test_opening_window_days_are_included_in_year_and_run() -> None:
    """Recorded non-accruing days remain suspended in the year and request."""
    day = date(2026, 1, 5)
    window = ExtraMonthWindow(
        ExtraMonthKind.THIRTEENTH, 2026, day, Decimal(0), non_accruing_days=(day,)
    )
    state = PeriodState.zero()
    state = replace(
        state, accrual=replace(state.accrual, extra_month_windows=(window,))
    )
    plan = year(commercio_l4(), opening_state=state)
    year_plan = services.plan_year(plan, _CALENDAR)
    assert day in year_plan.non_accruing
    run = PayrollRun.regular(2026, 2)
    payment = PaymentId(run.identifier, date(2026, 2, 28))
    request = services.run_request(plan, year_plan, run, payment, state, None)
    assert request.plan_accrual_days is not None
    assert day in request.plan_accrual_days.non_accruing


def test_maternity_share_is_carried_to_year_plan() -> None:
    """A 20% contractual share applies to the maternity leave days."""
    event = MaternityLeaveEvent(date(2026, 3, 1), date(2026, 3, 2))
    plan = year(commercio_l4(), periods={3: replace(RESIDENT_ALGHERO, events=(event,))})
    result = services.plan_year(plan, _CALENDAR, extra_month_share=Decimal("0.2"))
    assert result.leave_share is not None
    assert result.leave_share.share == Decimal("0.2")


def test_run_uses_opening_history_for_balancing() -> None:
    """An opened plan balances ratei against the run's current state."""
    schedule = ExtraMonthSchedule(ExtraMonthKind.THIRTEENTH, "thirteenth", 12)
    calendar = WorkCalendar(year=2026, extra_months=(schedule,))
    state = PeriodState.zero()
    plan = year(commercio_l4(), opening_state=state)
    year_plan = services.plan_year(plan, calendar)
    run = next(r for r in year_plan.schedule.runs if r.run_kind == "thirteenth")
    payment = PaymentId(run.identifier, date(2026, 12, 28))
    with (
        patch(_MODULE + "PlanRatei", wraps=PlanRatei) as ratei,
        patch(
            _MODULE + "with_weighted_balance", wraps=with_weighted_balance
        ) as balance,
    ):
        services.run_request(plan, year_plan, run, payment, state, None)
    assert ratei.call_args.args[3] is state
    assert balance.call_args.args[2] is state
    assert balance.call_args.args[3] == Decimal(1)


def test_run_uses_cash_year_facts_for_same_tax_year() -> None:
    """A cash-year override supplies the current year and other-employer facts."""
    plan = year(commercio_l4())
    assert plan.current_year is not None
    cash = replace(plan.current_year, other_employment_inps_base=Decimal(100))
    year_plan = services.plan_year(plan, _CALENDAR)
    run = PayrollRun.regular(2026, 1)
    payment = PaymentId(run.identifier, date(2026, 1, 28))
    state = PeriodState.zero()
    with patch(_MODULE + "with_other_employers", wraps=with_other_employers) as other:
        request = services.run_request(
            plan, year_plan, run, payment, state, None, cash_year_facts=cash
        )
    assert request.current_year == cash
    other.assert_called_once_with(state, cash, 2026)


def test_year_includes_unpaid_days_even_without_other_suspensions() -> None:
    """Unpaid days are unioned with, not intersected with, other absences."""
    day = date(2026, 2, 9)
    plan = year(commercio_l4())
    with (
        patch(
            _MODULE + "plan_unpaid_days", return_value=(frozenset({day}), frozenset())
        ),
        patch(_MODULE + "non_accruing_days", return_value=frozenset()),
    ):
        result = services.plan_year(plan, _CALENDAR)
    assert result.non_accruing == frozenset({day})


def test_run_adds_days_recorded_after_year_was_planned() -> None:
    """Days in the run's later state also suspend its year accrual."""
    day = date(2026, 1, 5)
    plan = year(commercio_l4())
    year_plan = services.plan_year(plan, _CALENDAR)
    window = ExtraMonthWindow(
        ExtraMonthKind.THIRTEENTH, 2026, day, Decimal(0), non_accruing_days=(day,)
    )
    state = PeriodState.zero()
    state = replace(
        state, accrual=replace(state.accrual, extra_month_windows=(window,))
    )
    run = PayrollRun.regular(2026, 2)
    payment = PaymentId(run.identifier, date(2026, 2, 28))
    request = services.run_request(plan, year_plan, run, payment, state, None)
    assert request.plan_accrual_days is not None
    assert day in request.plan_accrual_days.non_accruing


def test_termination_validation_receives_the_end_date() -> None:
    """Unpaid extra runs are checked against the actual termination date."""
    end = date(2026, 6, 30)
    plan = year(commercio_l4(EmploymentPeriod(date(2026, 1, 1), end)))
    with patch(
        _MODULE + "reject_facts_of_unpaid_runs",
        wraps=reject_facts_of_unpaid_runs,
    ) as reject:
        services.plan_year(
            plan, _CALENDAR, extra_payment_dates={"thirteenth": date(2026, 12, 20)}
        )
    assert reject.call_args.args[3] == end


def test_year_carries_contractual_reduced_pay_shares() -> None:
    """The school agreement pays a criminal-case suspension at half pay."""
    day = date(2026, 6, 1)
    event = AbsenceEvent(
        day, hours=Decimal(8), reason="criminal_case_suspension", suspends_accrual=False
    )
    plan = year(commercio_l4(), periods={6: replace(RESIDENT_ALGHERO, events=(event,))})
    result = services.plan_year(
        plan, _CALENDAR, ccnl=load_ccnl("istruzione-ricerca-aran")
    )
    assert result.reduced_pay_days[day] == Decimal("0.5")


def test_an_employment_with_no_day_in_the_year_has_no_run_to_compute() -> None:
    """Employed in 2025 only: the 2026 calendar has no run of it."""
    calendar = standard_calendar(
        load_ccnl("commercio-confcommercio"), 2026, date(2026, 1, 1)
    )
    ended = EmploymentPeriod(date(2025, 1, 1), date(2025, 12, 31))

    with pytest.raises(InvalidInputError) as raised:
        services.select_runs(calendar, ended)

    assert raised.value.feature == "employment_facts"
