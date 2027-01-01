"""Facts passed to each payment in a withholding sequence."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import MagicMock, patch

from italian_payroll_engine.assurance.policies import EngineMode
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.irpef.other_income.inputs import CurrentYearTaxFacts
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.year.payment import services as payment_services
from italian_payroll_engine.year.payment.sequence import services
from tests.integration.italian_payroll_engine.year.coverage.test_services import _plan

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_MODULE = "italian_payroll_engine.year.payment.sequence.services."


def _one_payment(cash: CurrentYearTaxFacts | None = None) -> PeriodResult:
    repo = bundled_repository()
    prepared = payment_services.prepare_year(_plan(), repo)
    payment = prepared.payments[0]
    opening = PeriodState.zero()
    schedule = payment_services.tax_year_schedule(2026, opening, (payment,))
    engine = services.Engine(
        repo, bundled_policies(), "test-version", EngineMode.OPERATIONAL
    )
    return services.compute_payments((payment,), schedule, opening, engine, cash)[0]


def test_cash_year_other_employer_base_reaches_closing_state() -> None:
    """The stated INPS base of other employments is carried forward."""
    cash = replace(
        CurrentYearTaxFacts.employment_only(2026, date(2026, 1, 1)),
        other_employment_inps_base=Decimal(100),
    )
    result = _one_payment(cash)
    assert result.closing_state.accrual.inps_base(2026).other_employers == Decimal(100)


def test_payment_result_records_engine_bundle_version() -> None:
    """The payment records the version used to calculate it."""
    assert _one_payment().bundle_version == "test-version"


def test_payment_result_records_engine_mode() -> None:
    """The payment records the operational payability policy."""
    assert _one_payment().mode is EngineMode.OPERATIONAL


def test_payment_request_uses_sequence_schedule() -> None:
    """The request uses the schedule containing the planned payment's slot."""
    prepared = payment_services.prepare_year(_plan(), bundled_repository())
    payment = prepared.payments[0]
    opening = PeriodState.zero()
    schedule = payment_services.tax_year_schedule(2026, opening, (payment,))
    with (
        patch(_MODULE + "run_request") as request,
        patch(_MODULE + "calculate_period"),
    ):
        services.compute_payments((payment,), schedule, opening, MagicMock())
    assert request.call_args.args[5] is schedule


def test_payment_request_preserves_uncovered_runs() -> None:
    """Runs omitted for missing salary rules reach the payment request."""
    prepared = payment_services.prepare_year(_plan(), bundled_repository())
    payment = prepared.payments[0]
    opening = PeriodState.zero()
    schedule = payment_services.tax_year_schedule(2026, opening, (payment,))
    assert [run.month for run in payment.uncovered] == [1, 2]
    with (
        patch(_MODULE + "run_request") as request,
        patch(_MODULE + "calculate_period"),
    ):
        services.compute_payments((payment,), schedule, opening, MagicMock())
    assert request.call_args.kwargs["uncovered"] == payment.uncovered
