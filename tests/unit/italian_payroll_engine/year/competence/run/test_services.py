"""The facts carried from a competence-year plan to its runs."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import patch

import pytest

from italian_payroll_engine.absence.insured.inputs import MaternityLeaveEvent
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.calendar.models import WorkCalendar
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.calendar.services import standard_calendar
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.payment_day.models import ExtraMonthPay
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent, MonthlyRateiEvent
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.models import MonthAccrualRule
from italian_payroll_engine.extra_month.qualification.services import non_accruing_days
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
from italian_payroll_engine.irpef.other_income.inputs import CurrentYearTaxFacts
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.sickness.cumulation.worker.models import worker_facts
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant
from italian_payroll_engine.withholding.schedule.models import WithholdingSchedule
from italian_payroll_engine.year.competence.run import services
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    RESIDENT_ALGHERO,
    commercio_l4,
    year,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_CALENDAR = WorkCalendar(year=2026)
_THIRTEENTH = ExtraMonthSchedule(ExtraMonthKind.THIRTEENTH, "thirteenth", 12)
_EXTRA_CALENDAR = WorkCalendar(year=2026, extra_months=(_THIRTEENTH,))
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


@pytest.mark.parametrize(
    ("minimum", "pattern", "expected"),
    [(15, None, 2), (20, None, 1), (15, WorkPattern(months=frozenset({2})), 1)],
    ids=["both-months", "19-days-below-threshold", "january-not-worked"],
)
def test_termination_settlement_respects_threshold_and_worked_months(
    minimum: int, pattern: WorkPattern | None, expected: int
) -> None:
    """January has 31 days unless idle; February has only 19 employed days."""
    period = EmploymentPeriod(date(2026, 1, 1), date(2026, 2, 19))
    plan = year(replace(commercio_l4(period), work_pattern=pattern))
    rule = MonthAccrualRule(min_days=minimum)

    result = services.plan_year(plan, _EXTRA_CALENDAR, accrual_rule=rule)

    assert result.accrual_rule == rule
    (settlement,) = result.settlements[PayrollRun.regular(2026, 2).run_id]
    assert settlement.accrued == expected


def test_termination_settlement_marks_an_unknown_day_at_the_threshold() -> None:
    """An unstated absence could drop January from 15 qualifying days to 14."""
    day = date(2026, 1, 5)
    period = EmploymentPeriod(date(2026, 1, 1), date(2026, 1, 15))
    plan = year(commercio_l4(period)).with_events(1, AbsenceEvent(day, Decimal(8)))

    result = services.plan_year(plan, _EXTRA_CALENDAR)

    (settlement,) = result.settlements[PayrollRun.regular(2026, 1).run_id]
    assert settlement.accrued == 1
    assert settlement.undetermined


def test_year_without_contract_has_empty_reduced_pay_days() -> None:
    """Without a contract there are no contractual reduced-pay shares."""
    assert services.plan_year(year(commercio_l4()), _CALENDAR).reduced_pay_days == {}


def test_regular_run_carries_the_payment_plan() -> None:
    """Keep the explicit tax-year schedule, future payment and uncovered run."""
    plan = year(commercio_l4())
    year_plan = services.plan_year(plan, _CALENDAR)
    run = PayrollRun.regular(2026, 1)
    payment = plan.payment_for(run)
    future = (plan.payment_for(PayrollRun.regular(2026, 2)),)
    uncovered = (PayrollRun.regular(2026, 3).identifier,)
    schedule = WithholdingSchedule.of_payments(2026, (payment, *future), {})

    request = services.run_request(
        plan,
        year_plan,
        run,
        payment,
        PeriodState.zero(),
        schedule,
        planned_payments=future,
        uncovered=uncovered,
    )

    assert request.planned_payments == future
    assert request.withholding_schedule == schedule
    assert request.uncovered_runs == uncovered
    assert request.extra_month_settlements == ()
    assert request.extra_month_accrual is None


def test_regular_run_keeps_its_events_and_prior_year_income() -> None:
    """Specific run facts and the declared prior income override input defaults."""
    event = AbsenceEvent(date(2026, 1, 5), Decimal(8), suspends_accrual=False)
    plan = year(commercio_l4()).with_events(1, event)
    year_plan = services.plan_year(plan, _CALENDAR)
    run = PayrollRun.regular(2026, 1)

    request = services.run_request(
        plan, year_plan, run, plan.payment_for(run), PeriodState.zero(), None
    )

    assert request.events == (event,)
    assert request.prior_year.employment_income == Decimal(40_000)


def test_run_carries_checked_hours_for_each_employment_stretch() -> None:
    """The change from 40 to 20 hours splits January and halves its later ratio."""
    change = date(2026, 1, 16)
    half_time = WeeklyHours(Decimal(20))
    plan = year(
        commercio_l4(), changes=(EmploymentChange(change, weekly_hours=half_time),)
    )
    year_plan = services.plan_year(plan, _EXTRA_CALENDAR)
    run = PayrollRun.regular(2026, 1)

    request = services.run_request(
        plan, year_plan, run, plan.payment_for(run), PeriodState.zero(), None
    )

    assert request.plan_accrual_days is not None
    assert request.plan_accrual_days.extra_months == (_THIRTEENTH,)
    assert request.plan_accrual_days.hours == (
        (date.min, Decimal(1)),
        (change, Decimal("0.5")),
    )
    assert [(s.starts_on, s.weekly_hours) for s in request.month_segments] == [
        (date(2026, 1, 1), WeeklyHours(Decimal(40))),
        (change, half_time),
    ]


def test_extra_month_run_receives_its_year_accrual() -> None:
    """A December thirteenth is counted over the employment year."""
    plan = year(commercio_l4())
    year_plan = services.plan_year(plan, _EXTRA_CALENDAR)
    run = next(r for r in year_plan.schedule.runs if r.run_kind == "thirteenth")
    payment = PaymentId(run.identifier, date(2026, 12, 28))
    request = services.run_request(
        plan, year_plan, run, payment, PeriodState.zero(), None
    )
    assert request.extra_month_accrual is not None
    assert request.extra_month_accrual.kind is ExtraMonthKind.THIRTEENTH
    assert request.extra_month_accrual.accrued == 12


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


def test_year_takes_the_maternity_days_from_the_extra_months_of_the_clause() -> None:
    """Farmacie art. 63: the two days are out of the 14th only."""
    event = MaternityLeaveEvent(date(2026, 3, 1), date(2026, 3, 2))
    plan = year(commercio_l4(), periods={3: replace(RESIDENT_ALGHERO, events=(event,))})
    ccnl = load_ccnl("farmacie-private-h121")
    result = services.plan_year(plan, _CALENDAR, ccnl=ccnl)
    lost = frozenset({date(2026, 3, 1), date(2026, 3, 2)})
    assert result.without(ExtraMonthKind.FOURTEENTH) == lost
    assert result.without(ExtraMonthKind.THIRTEENTH) == frozenset()


@pytest.mark.parametrize(("resumed", "scale"), [(True, "0.8"), (False, "1")])
def test_run_uses_recorded_weights_only_for_a_resumed_plan(
    *, resumed: bool, scale: str
) -> None:
    """Resuming keeps 2 weighted ratei, adds 6 * 0.5 and deducts 1 paid.

    This leaves a weight of 4 across 10 unpaid twelfths at half time:
    4 / (10 * 0.5) = 0.8. A fresh plan uses its own constant hours.
    """
    initial = PeriodState.zero()
    employment = replace(commercio_l4(), weekly_hours=WeeklyHours(Decimal(20)))
    plan = year(employment, opening_state=initial if resumed else None)
    year_plan = services.plan_year(plan, _EXTRA_CALENDAR)
    run = next(r for r in year_plan.schedule.runs if r.run_kind == "thirteenth")
    window = ExtraMonthWindow(
        ExtraMonthKind.THIRTEENTH,
        2026,
        date(2026, 6, 30),
        Decimal(6),
        weighted=Decimal(2),
        liquidated=Decimal(2),
        liquidated_weighted=Decimal(1),
    )
    state = replace(
        initial, accrual=replace(initial.accrual, extra_month_windows=(window,))
    )

    request = services.run_request(
        plan, year_plan, run, plan.payment_for(run), state, None
    )

    assert request.extra_month_accrual is not None
    assert request.extra_month_accrual.accrued == 10
    assert request.extra_month_accrual.scale == Decimal(scale)


@pytest.mark.parametrize(
    ("paid_on", "cash_year", "expected_base"),
    [
        (date(2026, 12, 28), 2026, 100),
        (date(2027, 1, 13), 2027, 75),
        (date(2026, 12, 28), None, 75),
    ],
    ids=["same-year-override", "late-payment", "no-override"],
)
def test_run_separates_cash_year_facts_from_competence_inps_base(
    paid_on: date, cash_year: int | None, expected_base: int
) -> None:
    """Only a same-year override replaces the competence year's INPS base."""
    run = PayrollRun.regular(2026, 12)
    plan = year(commercio_l4(), payment_dates={run.run_id: paid_on})
    assert plan.current_year is not None
    declared = replace(plan.current_year, other_employment_inps_base=Decimal(75))
    plan = replace(plan, current_year=declared)
    cash = (
        None
        if cash_year is None
        else replace(
            CurrentYearTaxFacts.employment_only(cash_year, date(2026, 1, 1)),
            other_employment_inps_base=Decimal(100),
        )
    )
    year_plan = services.plan_year(plan, _CALENDAR)

    request = services.run_request(
        plan,
        year_plan,
        run,
        plan.payment_for(run),
        PeriodState.zero(),
        None,
        cash_year_facts=cash,
    )

    assert request.current_year == (declared if cash is None else cash)
    base = request.opening_state.accrual.inps_base(2026)
    assert base.other_employers == Decimal(expected_base)


def test_year_includes_unpaid_days_even_without_other_suspensions() -> None:
    """Unpaid days are unioned with, not intersected with, other absences."""
    day = date(2026, 2, 9)
    contract = load_ccnl("turismo-federalberghi")
    employment = replace(commercio_l4(), ccnl_id=contract.meta.ccnl_id)
    plan = year(employment).with_events(2, AbsenceEvent(day, Decimal(8)))

    result = services.plan_year(plan, _CALENDAR, ccnl=contract)

    assert result.non_accruing == frozenset({day})


def test_run_adds_days_recorded_after_year_was_planned() -> None:
    """Suspended and unknown days in the run state supplement the plan's days."""
    day = date(2026, 1, 5)
    carried_unknown = date(2026, 1, 6)
    planned_unknown = date(2026, 2, 9)
    plan = year(commercio_l4()).with_events(
        2, AbsenceEvent(planned_unknown, Decimal(8))
    )
    year_plan = services.plan_year(plan, _CALENDAR)
    window = ExtraMonthWindow(
        ExtraMonthKind.THIRTEENTH,
        2026,
        date(2026, 1, 31),
        Decimal(1),
        non_accruing_days=(day,),
        unknown_days=(carried_unknown,),
    )
    state = PeriodState.zero()
    state = replace(
        state, accrual=replace(state.accrual, extra_month_windows=(window,))
    )
    run = PayrollRun.regular(2026, 2)
    payment = PaymentId(run.identifier, date(2026, 2, 28))
    request = services.run_request(plan, year_plan, run, payment, state, None)
    assert request.plan_accrual_days is not None
    assert request.plan_accrual_days.non_accruing == frozenset({day})
    assert request.plan_accrual_days.unknown == frozenset({
        planned_unknown,
        carried_unknown,
    })


@pytest.mark.parametrize(
    ("payment_day", "with_facts", "has_extra_run"),
    [(20, True, True), (21, False, False), (21, True, False)],
    ids=["paid-on-last-day", "settled-at-termination", "unpaid-run-has-facts"],
)
def test_extra_run_is_paid_through_the_last_employed_day(
    payment_day: int, *, with_facts: bool, has_extra_run: bool
) -> None:
    """An extra run paid after termination is removed and cannot carry facts."""
    end = date(2026, 12, 20)
    plan = year(commercio_l4(EmploymentPeriod(date(2026, 1, 1), end)))
    dates = {"thirteenth": date(2026, 12, payment_day)}
    if with_facts:
        event = AbsenceEvent(end, Decimal(8), suspends_accrual=False)
        plan = plan.with_events("2026-12-thirteenth", event)
    if with_facts and not has_extra_run:
        with pytest.raises(
            InvalidInputError, match=r"termination on 2026-12-20"
        ) as raised:
            services.plan_year(plan, _EXTRA_CALENDAR, extra_payment_dates=dates)
        assert raised.value.field == "CompetenceYearPlan.periods"
        return

    result = services.plan_year(plan, _EXTRA_CALENDAR, extra_payment_dates=dates)

    extra_runs = [r for r in result.schedule.runs if r.run_kind == "thirteenth"]
    assert bool(extra_runs) is has_extra_run
    run = PayrollRun.regular(2026, 12)
    expected = [] if has_extra_run else [12]
    assert [a.accrued for a in result.settlements[run.run_id]] == expected


def test_termination_run_receives_the_unpaid_thirteenth() -> None:
    """Two full months are paid on the termination run instead of December."""
    period = EmploymentPeriod(date(2026, 1, 1), date(2026, 2, 28))
    plan = year(commercio_l4(period))
    year_plan = services.plan_year(plan, _EXTRA_CALENDAR)
    run = PayrollRun.regular(2026, 2)

    request = services.run_request(
        plan, year_plan, run, plan.payment_for(run), PeriodState.zero(), None
    )

    assert request.extra_month_settlements is not None
    (settlement,) = request.extra_month_settlements
    assert settlement.kind is ExtraMonthKind.THIRTEENTH
    assert settlement.accrued == 2


@pytest.mark.parametrize(("hire_day", "expected"), [(12, 1), (13, 0)])
def test_monthly_rateo_uses_the_year_threshold(hire_day: int, expected: int) -> None:
    """January pays its own rateo with 20 employed days, not with 19."""
    period = EmploymentPeriod(date(2026, 1, hire_day))
    plan = year(commercio_l4(period)).with_events(
        1, MonthlyRateiEvent(date(2026, 1, 15))
    )
    rule = MonthAccrualRule(min_days=20)
    year_plan = services.plan_year(plan, _EXTRA_CALENDAR, accrual_rule=rule)
    run = PayrollRun.regular(2026, 1)

    request = services.run_request(
        plan, year_plan, run, plan.payment_for(run), PeriodState.zero(), None
    )

    assert request.extra_month_settlements is not None
    (rateo,) = request.extra_month_settlements
    assert rateo.kind is ExtraMonthKind.THIRTEENTH
    assert rateo.accrued == expected


def test_monthly_rateo_is_excluded_from_termination_settlement() -> None:
    """January pays its own rateo, so only February is left to settle."""
    period = EmploymentPeriod(date(2026, 1, 1), date(2026, 2, 28))
    plan = year(commercio_l4(period)).with_events(
        1, MonthlyRateiEvent(date(2026, 1, 15))
    )

    result = services.plan_year(plan, _EXTRA_CALENDAR)

    assert result.without(ExtraMonthKind.THIRTEENTH) == frozenset(
        date(2026, 1, day) for day in range(1, 32)
    )
    (settlement,) = result.settlements[PayrollRun.regular(2026, 2).run_id]
    assert settlement.accrued == 1


def test_extra_month_without_kind_specific_days_still_excludes_common_days() -> None:
    """The default empty kind map must not drop a day common to all extras."""
    day = date(2026, 1, 5)
    result = services.YearPlan(
        schedule=services.select_runs(_EXTRA_CALENDAR, None),
        non_accruing=frozenset({day}),
        extra_months={},
        settlements={},
    )

    assert result.without(ExtraMonthKind.THIRTEENTH) == frozenset({day})


def test_contract_named_leave_suspends_year_accrual_without_explicit_flag() -> None:
    """Autoscuole drug rehabilitation leave does not accrue seniority or ratei."""
    day = date(2026, 6, 1)
    contract = load_ccnl("autoscuole-unasca")
    employment = replace(commercio_l4(), ccnl_id=contract.meta.ccnl_id)
    plan = year(employment).with_events(
        6, AbsenceEvent(day, Decimal(8), reason="drug_rehabilitation")
    )

    result = services.plan_year(plan, _CALENDAR, ccnl=contract)

    assert result.non_accruing == frozenset({day})


def test_year_carries_contractual_reduced_pay_shares() -> None:
    """The school agreement pays a criminal-case suspension at half pay."""
    day = date(2026, 6, 1)
    event = AbsenceEvent(
        day, hours=Decimal(8), reason="criminal_case_suspension", suspends_accrual=False
    )
    plan = year(commercio_l4(), periods={6: replace(RESIDENT_ALGHERO, events=(event,))})
    result = services.plan_year(
        replace(plan, employment=replace(plan.employment, level_code="ASSISTENTE")),
        _CALENDAR,
        ccnl=load_ccnl("istruzione-ricerca-aran"),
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


def _november(ccnl_id: str = "commercio-confcommercio") -> CCNL:
    """Return the CCNL with a thirteenth that is the pay of November.

    Returns:
        A copy with the rule.
    """
    ccnl = load_ccnl(ccnl_id)
    rule = ExtraMonthPay(
        kind="thirteenth",
        month=11,
        provenance=RuleProvenance(status=ProvenanceStatus.ASSUMED),
    )
    parameters = ccnl.parameters.model_copy(update={"extra_month_pay": (rule,)})
    return ccnl.model_copy(update={"parameters": parameters})


@pytest.mark.parametrize(
    ("hired", "level"), [(date(2020, 1, 1), "4"), (date(2026, 12, 1), "III")]
)
def test_the_thirteenth_takes_the_level_of_the_month_of_its_pay(
    hired: date, level: str
) -> None:
    """Level III from 15 December: not for who had a pay in November."""
    change = EmploymentChange(date(2026, 12, 15), level_code="III")
    plan = year(commercio_l4(EmploymentPeriod(hired)), changes=(change,))
    year_plan = services.plan_year(plan, _EXTRA_CALENDAR, ccnl=_november())
    run = PayrollRun.thirteenth(2026, 12)

    request = services.run_request(
        plan, year_plan, run, plan.payment_for(run), PeriodState.zero(), None
    )

    assert request.level_code == level


def test_a_year_without_its_contract_ties_no_extra_month() -> None:
    """No CCNL, no clause on the month of the pay."""
    plan = year(commercio_l4())
    assert services.plan_year(plan, _EXTRA_CALENDAR).extra_month_pay == ()
    contract = _november()
    assert (
        services.plan_year(plan, _EXTRA_CALENDAR, ccnl=contract).extra_month_pay
        == contract.parameters.extra_month_pay
    )
