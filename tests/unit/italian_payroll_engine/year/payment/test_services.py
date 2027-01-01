"""Tax-year payment preparation and opening-state boundaries."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.calendar.models import WorkCalendar
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.extra_month.qualification.services import (
    worker_accrual_rule,
)
from italian_payroll_engine.extra_month.schedule.rules import settlement_payment_date
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.year.competence.run.services import plan_year
from italian_payroll_engine.year.payment import services
from tests.integration.italian_payroll_engine.year.coverage.test_services import _plan
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)

_MODULE = "italian_payroll_engine.year.payment.services."


def test_other_tax_year_is_rejected_even_without_totals() -> None:
    """An otherwise empty opening bound to another year is invalid."""
    with pytest.raises(InvalidInputError):
        services.check_opening(fresh_tax_year(2025), 2026, "opening")


def test_unidentified_earnings_are_rejected() -> None:
    """Cash totals without their originating payments cannot be resumed."""
    state = fresh_tax_year(2026)
    cash = replace(
        state.cash, earnings=replace(state.cash.earnings, gross=Decimal(100))
    )
    with pytest.raises(InvalidInputError):
        services.check_opening(replace(state, cash=cash), 2026, "opening")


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


def test_preparation_returns_the_resolved_calendar() -> None:
    """The prepared year exposes the calendar used to plan its runs."""
    plan = year(commercio_l4())
    prepared = services.prepare_year(plan, bundled_repository())
    assert prepared.calendar.year == plan.year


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


def test_fractional_extra_month_is_carried_to_payment() -> None:
    """A half fourteenth carries half a monthly pay, not a full month."""
    calendar = WorkCalendar.from_additional_months(2026, Decimal("13.5"))
    with patch(_MODULE + "effective_calendar", return_value=calendar):
        prepared = services.prepare_year(year(commercio_l4()), bundled_repository())
    extra = next(p for p in prepared.payments if p.run.run_kind.value == "fourteenth")
    assert extra.pay_fraction == Decimal("0.5")
