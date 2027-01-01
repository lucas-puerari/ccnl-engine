"""Facts passed to each payment in a withholding sequence."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.year.payment import services as payment_services
from italian_payroll_engine.year.payment.sequence import services
from tests.integration.italian_payroll_engine.year.coverage.test_services import _plan

_MODULE = "italian_payroll_engine.year.payment.sequence.services."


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
