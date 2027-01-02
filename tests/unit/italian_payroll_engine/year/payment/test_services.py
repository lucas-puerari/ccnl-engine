"""Tax-year payment preparation and opening-state boundaries."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.balance.obligation.models import (
    ULTERIORE_RECOVERY,
    EmploymentObligations,
    RecoveryObligation,
)
from italian_payroll_engine.calendar.inputs import (
    CalendarOverride,
    CalendarOverrideReason,
)
from italian_payroll_engine.calendar.models import WorkCalendar
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import ParentalLeaveEvent, ParentalLeaveTaken
from italian_payroll_engine.extra_month.qualification.services import (
    worker_accrual_rule,
)
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.extra_month.schedule.rules import (
    settlement_payment_date,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan
from italian_payroll_engine.year.competence.run.services import plan_year
from italian_payroll_engine.year.payment import services
from tests.integration.italian_payroll_engine.year.coverage.test_services import _plan
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)
from tests.unit.italian_payroll_engine.builders import year_plan

_FIPE = "pubblici-esercizi-fipe-angem"
_MODULE = "italian_payroll_engine.year.payment.services."


@pytest.mark.parametrize(
    ("opening_year", "gross"),
    [
        pytest.param(2025, 0, id="other-year"),
        pytest.param(2026, 100, id="unidentified-earnings"),
    ],
)
def test_invalid_opening_reports_the_tax_year_feature(
    opening_year: int, gross: int
) -> None:
    """An opening must belong to this year and identify the payments in its totals."""
    state = fresh_tax_year(opening_year)
    cash = replace(
        state.cash, earnings=replace(state.cash.earnings, gross=Decimal(gross))
    )
    with pytest.raises(InvalidInputError) as error:
        services.check_opening(replace(state, cash=cash), 2026, "opening")
    assert error.value.field == "opening"
    assert error.value.feature == "tax_year"


def test_opening_can_carry_a_recovery_without_payments() -> None:
    """A prior-year recovery is an employment obligation, not a cash total."""
    state = fresh_tax_year(2026)
    recovery = RecoveryPlan(ULTERIORE_RECOVERY, Decimal(100), Decimal(10), 10, 0)
    obligations = EmploymentObligations(
        recoveries=(RecoveryObligation(2025, recovery),)
    )
    opening = replace(state, cash=replace(state.cash, obligations=obligations))
    assert services.check_opening(opening, 2026, "opening") == opening


def test_opening_payment_is_preserved_in_schedule() -> None:
    """A closed payment remains identifiable in its withholding slot."""
    prepared = services.prepare_year(year(commercio_l4()), bundled_repository())
    payment = prepared.payments[0].payment
    state = fresh_tax_year(2026)
    state = replace(
        state,
        cash=replace(state.cash, payments=(payment,)),
        accrual=replace(state.accrual, competence_runs=(payment.run_id,)),
    )
    schedule = services.tax_year_schedule(2026, state, ())
    assert schedule.slots[0].payment == payment
    assert services.check_opening(state, 2026, "opening") == state


def test_nonmatching_payment_does_not_hide_later_payment() -> None:
    """A payment of a different tax year is skipped, not the rest of the plan."""
    plan = year(commercio_l4(), payment_dates={"2026-01-regular": date(2026, 1, 28)})
    prepared = services.prepare_year(plan, bundled_repository())
    later = prepared.payments[1]
    other = replace(
        prepared.payments[0],
        payment=replace(prepared.payments[0].payment, payment_date=date(2027, 2, 1)),
    )
    reordered = replace(prepared, payments=(other, later))
    assert services.tax_year_payments((reordered,), 2026, PeriodState.zero()) == (
        later,
    )


def test_closed_payment_does_not_hide_later_payment() -> None:
    """An already paid run is skipped without stopping the remaining plan."""
    prepared = services.prepare_year(year(commercio_l4()), bundled_repository())
    first, later = prepared.payments[:2]
    state = fresh_tax_year(2026)
    state = replace(
        state,
        cash=replace(state.cash, payments=(first.payment,)),
        accrual=replace(state.accrual, competence_runs=(first.payment.run_id,)),
    )
    limited = replace(prepared, payments=(first, later))
    assert services.tax_year_payments((limited,), 2026, state) == (later,)


def test_conflicting_closed_run_reports_accrual_feature() -> None:
    """A run already paid on another date is rejected as an accrual conflict."""
    prepared = services.prepare_year(year(commercio_l4()), bundled_repository())
    planned = prepared.payments[0]
    previous = replace(planned.payment, payment_date=date(2026, 1, 1))
    state = fresh_tax_year(2026)
    state = replace(
        state,
        cash=replace(state.cash, payments=(previous,)),
        accrual=replace(state.accrual, competence_runs=(planned.payment.run_id,)),
    )
    with pytest.raises(InvalidInputError) as error:
        services.tax_year_payments(
            (replace(prepared, payments=(planned,)),), 2026, state
        )
    assert error.value.feature == "accrual_state"
    assert "a run is paid once" in str(error.value)


def test_preparation_preserves_uncovered_runs() -> None:
    """The two months before the salary table are reported on the year and payments."""
    prepared = services.prepare_year(_plan(), bundled_repository())
    assert [u.payment.competence.month for u in prepared.uncovered] == [1, 2]
    assert all([r.month for r in p.uncovered] == [1, 2] for p in prepared.payments)


def test_preparation_preserves_the_plan_and_resolved_calendar() -> None:
    """The prepared year and its payments retain the input plan."""
    plan = year(commercio_l4())
    prepared = services.prepare_year(plan, bundled_repository())
    assert prepared.calendar.year == plan.year
    assert prepared.plan == plan
    assert all(payment.plan == plan for payment in prepared.payments)


def test_preparation_passes_worker_level_and_contract_to_accrual() -> None:
    """The worker's level and non-apprentice status select the accrual rule."""
    plan = year(commercio_l4())
    with patch(_MODULE + "worker_accrual_rule", wraps=worker_accrual_rule) as rule:
        services.prepare_year(plan, bundled_repository())
    assert rule.call_args.args[1] == plan.employment.level_code
    assert rule.call_args.kwargs["apprentice"] is False


def test_preparation_passes_maternity_rule_and_contract_to_planner() -> None:
    """The planner receives the contractual maternity rule and CCNL."""
    worker = replace(
        commercio_l4(), ccnl_id="istituzioni-servizi-socio-assistenziali-anaste"
    )
    plan = year(worker)
    with patch(_MODULE + "plan_year", wraps=plan_year) as planner:
        prepared = services.prepare_year(plan, bundled_repository())
    assert planner.call_args.args[3] == Decimal("0.20")
    assert planner.call_args.kwargs["ccnl"] == prepared.ccnl


def test_preparation_uses_declared_category_on_a_shared_level() -> None:
    """Lavanderie art. 111 counts two weeks as a month for an operaio."""
    plan = year_plan(
        2026,
        "lavanderie-industriali-assosistema",
        "A2",
        category=WorkerCategory.OPERAIO,
    )
    prepared = services.prepare_year(plan, bundled_repository())
    assert prepared.payments[0].year_plan.accrual_rule.min_days == 14


def test_parental_leave_before_renewal_excludes_only_the_fourteenth() -> None:
    """FIPE arts. 183 and 184 keep the thirteenth but not yet the fourteenth."""
    leave = ParentalLeaveEvent(
        date(2026, 3, 10),
        date(2026, 3, 11),
        date(2025, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
    )
    plan = year_plan(2026, _FIPE, "4", events={3: (leave,)})
    prepared = services.prepare_year(plan, bundled_repository())
    days = prepared.payments[0].year_plan.kind_days
    assert days[ExtraMonthKind.THIRTEENTH] == frozenset()
    assert days[ExtraMonthKind.FOURTEENTH] == {date(2026, 3, 10), date(2026, 3, 11)}


@pytest.mark.parametrize(
    ("ccnl_id", "dates", "override", "expected"),
    [
        pytest.param(
            "commercio-confcommercio", {}, False, date(2026, 7, 1), id="fixed-day"
        ),
        pytest.param(
            _FIPE,
            {"2026-07-regular": date(2026, 7, 31)},
            False,
            date(2026, 7, 31),
            id="with-july-pay",
        ),
        pytest.param(
            "commercio-confcommercio",
            {"2026-06-fourteenth": date(2026, 7, 3)},
            False,
            date(2026, 7, 3),
            id="explicit-extra-date",
        ),
        pytest.param(
            "commercio-confcommercio",
            {},
            True,
            date(2026, 6, 20),
            id="calendar-override",
        ),
    ],
)
def test_fourteenth_payment_date_respects_the_plan_and_contract(
    ccnl_id: str, dates: dict[str, date], override: bool, expected: date
) -> None:
    """Use the contractual date unless the plan dates the run or sets its calendar."""
    calendar_override = (
        CalendarOverride(
            calendar=WorkCalendar.from_additional_months(2026, 14),
            reason=CalendarOverrideReason.PAYMENT_MONTH,
            note="Use the employer's calendar",
        )
        if override
        else None
    )
    plan = replace(
        year_plan(
            2026, ccnl_id, "4", payment_day=20, calendar_override=calendar_override
        ),
        payment_dates=dates,
    )
    prepared = services.prepare_year(plan, bundled_repository())
    extra = next(
        p for p in prepared.payments if p.run == PayrollRun.fourteenth(2026, 6)
    )
    assert extra.payment.payment_date == expected


@pytest.mark.parametrize(
    ("ccnl_id", "ended_on", "expected_run"),
    [
        pytest.param(
            "funivie-anef", date(2026, 6, 29), False, id="before-advance-service-cutoff"
        ),
        pytest.param(
            "commercio-confcommercio",
            date(2026, 7, 2),
            True,
            id="after-fourteenth-payday",
        ),
    ],
)
def test_extra_settlement_uses_the_fourteenth_cutoff(
    ccnl_id: str, ended_on: date, expected_run: bool
) -> None:
    """The fourteenth only has its own run if employment lasts to its cutoff."""
    plan = year_plan(
        2026,
        ccnl_id,
        "4",
        payment_day=20,
        employment_period=EmploymentPeriod(date(2026, 1, 1), ended_on),
    )
    prepared = services.prepare_year(plan, bundled_repository())
    assert (
        any(p.run == PayrollRun.fourteenth(2026, 6) for p in prepared.payments)
        is expected_run
    )


def test_late_hire_defers_fourteenth_to_december() -> None:
    """Funivie art. 21 grants no June advance to workers hired after 31 May."""
    plan = year_plan(
        2026, "funivie-anef", "4", employment_period=EmploymentPeriod(date(2026, 6, 1))
    )
    prepared = services.prepare_year(plan, bundled_repository())
    assert [
        p.run for p in prepared.payments if p.run.run_kind.value == "fourteenth"
    ] == [PayrollRun.fourteenth(2026, 12)]


def test_fractional_extra_month_is_carried_to_payment() -> None:
    """A half fourteenth carries half a monthly pay, not a full month."""
    calendar = WorkCalendar.from_additional_months(2026, Decimal("13.5"))
    with patch(_MODULE + "effective_calendar", return_value=calendar):
        prepared = services.prepare_year(year(commercio_l4()), bundled_repository())
    extra = next(p for p in prepared.payments if p.run.run_kind.value == "fourteenth")
    assert extra.pay_fraction == Decimal("0.5")


def test_extra_settlement_uses_extra_kind() -> None:
    """Settlement dates are resolved separately for each extra-month kind."""
    with patch(
        _MODULE + "settlement_payment_date", wraps=settlement_payment_date
    ) as settlement:
        services.prepare_year(year(commercio_l4()), bundled_repository())
    assert {call.args[1] for call in settlement.call_args_list} == {
        "thirteenth",
        "fourteenth",
    }
