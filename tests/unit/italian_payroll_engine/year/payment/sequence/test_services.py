"""Facts and state carried through a withholding sequence."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import patch

from italian_payroll_engine.assurance.policies import EngineMode
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.calendar.payment.models import PaymentId
from italian_payroll_engine.capability.results import CapabilityReport
from italian_payroll_engine.contribution.results import ContributionBreakdown
from italian_payroll_engine.irpef.other_income.inputs import CurrentYearTaxFacts
from italian_payroll_engine.irpef.results import TaxComputation
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.variable_pay.benefit.results import BenefitBreakdown
from italian_payroll_engine.year.payment import services as payment_services
from italian_payroll_engine.year.payment.sequence import services
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    year,
)

if TYPE_CHECKING:
    from italian_payroll_engine.pay_item.policies import PolicyResolver
    from italian_payroll_engine.period.ports import KnowledgeRepository
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_ENGINE = services.Engine(
    bundled_repository(), bundled_policies(), "bundle-7", EngineMode.OPERATIONAL
)


def _regular_payment(month: int) -> PaymentId:
    return PaymentId(PayrollRun.regular(2026, month).identifier, date(2026, month, 20))


def _record_payment(state: PeriodState, payment: PaymentId) -> PeriodState:
    return replace(
        state,
        accrual=replace(
            state.accrual,
            competence_runs=(*state.accrual.competence_runs, payment.run_id),
        ),
        cash=replace(
            state.cash, tax_year=2026, payments=(*state.cash.payments, payment)
        ),
    )


def _record_only(
    request: PeriodCalculationRequest,
    *,
    repo: KnowledgeRepository,
    resolver: PolicyResolver,
    bundle_version: str | None = None,
    mode: EngineMode = EngineMode.SIMULATION,
) -> PeriodResult:
    """Record the request's payment without performing payroll calculations.

    Returns:
        A result with the payment added to its opening state and no amounts.
    """
    assert request.run is not None
    payment = PaymentId(request.run.identifier, request.payment_date)
    zero = Decimal(0)
    return PeriodResult(
        period_id=request.period_id,
        run=request.run,
        payment_date=request.payment_date,
        period_gross=zero,
        period_net=zero,
        period_employer_cost=zero,
        closing_state=_record_payment(request.opening_state, payment),
        pay_items=(),
        ledger_entries=(),
        capability_report=CapabilityReport.empty(request.period_id.year),
        contribution_breakdown=ContributionBreakdown(zero, zero, ()),
        tax_computation=TaxComputation(zero, zero, zero, ()),
        benefit_breakdown=BenefitBreakdown(zero, zero, zero, zero, zero),
        bundle_version=bundle_version,
        mode=mode,
    )


def test_payment_request_uses_sequence_schedule() -> None:
    """Each request uses the schedule containing all the sequence's slots."""
    plan = year(commercio_l4())
    payments = payment_services.prepare_year(plan, _ENGINE.repo).payments[:2]
    opening = PeriodState.zero()
    schedule = payment_services.tax_year_schedule(2026, opening, payments)
    with patch.object(
        services, "calculate_period", side_effect=_record_only
    ) as compute:
        services.compute_payments(payments, schedule, opening, _ENGINE)

    assert [call.args[0].withholding_schedule for call in compute.call_args_list] == [
        schedule,
        schedule,
    ]


def test_payment_request_preserves_uncovered_runs() -> None:
    """Runs omitted for missing salary rules reach the payment request."""
    employment = replace(
        commercio_l4(), ccnl_id="universita-tecnologi-aran", level_code="TECNOLOGO"
    )
    prepared = payment_services.prepare_year(year(employment), _ENGINE.repo)
    payments = prepared.payments[:1]
    opening = PeriodState.zero()
    schedule = payment_services.tax_year_schedule(2026, opening, payments)
    with patch.object(
        services, "calculate_period", side_effect=_record_only
    ) as compute:
        services.compute_payments(payments, schedule, opening, _ENGINE)

    assert compute.call_args.args[0].uncovered_runs == tuple(
        PayrollRun.regular(2026, month).identifier for month in (1, 2)
    )


def test_payment_request_uses_cash_year_income() -> None:
    """Cash-year income takes precedence over the competence plan's income."""
    plan = year(commercio_l4())
    payments = payment_services.prepare_year(plan, _ENGINE.repo).payments[:1]
    opening = PeriodState.zero()
    schedule = payment_services.tax_year_schedule(2026, opening, payments)
    cash_facts = replace(
        CurrentYearTaxFacts.employment_only(2026, date(2026, 1, 1)),
        other_income=Decimal(500),
    )
    with patch.object(
        services, "calculate_period", side_effect=_record_only
    ) as compute:
        services.compute_payments(payments, schedule, opening, _ENGINE, cash_facts)

    assert compute.call_args.args[0].current_year == cash_facts


def test_each_payment_carries_forward_the_previous_closing_state() -> None:
    """Starting after January, February closes before March and both are returned."""
    january, february, march = (_regular_payment(month) for month in (1, 2, 3))
    plan = year(
        commercio_l4(),
        payment_dates={
            str(p.run_id): p.payment_date for p in (january, february, march)
        },
    )
    opening = _record_payment(PeriodState.zero(), january)
    prepared = payment_services.prepare_year(plan, _ENGINE.repo)
    payments = payment_services.tax_year_payments((prepared,), 2026, opening)[:2]
    schedule = payment_services.tax_year_schedule(2026, opening, payments)
    with patch.object(services, "calculate_period", _record_only):
        results = services.compute_payments(payments, schedule, opening, _ENGINE)

    assert [result.closing_state.cash.payments for result in results] == [
        (january, february),
        (january, february, march),
    ]


def test_each_payment_uses_the_sequence_engine() -> None:
    """Payments keep the engine's provenance, payability policy and dependencies."""
    plan = year(commercio_l4())
    payments = payment_services.prepare_year(plan, _ENGINE.repo).payments[:2]
    opening = PeriodState.zero()
    schedule = payment_services.tax_year_schedule(2026, opening, payments)
    with patch.object(
        services, "calculate_period", side_effect=_record_only
    ) as compute:
        results = services.compute_payments(payments, schedule, opening, _ENGINE)

    assert [(result.bundle_version, result.mode) for result in results] == [
        ("bundle-7", EngineMode.OPERATIONAL),
        ("bundle-7", EngineMode.OPERATIONAL),
    ]
    for call in compute.call_args_list:
        assert call.kwargs["repo"] is _ENGINE.repo
        assert call.kwargs["resolver"] is _ENGINE.resolver
