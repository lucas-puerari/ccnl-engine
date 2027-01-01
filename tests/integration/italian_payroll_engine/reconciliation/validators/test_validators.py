"""Integration tests for reconcile(): invariants hold on real period results."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import WelfareEvent
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.reconciliation.validators import reconcile
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.tax_credit.account.models import TrattamentoAccount
from tests.integration.italian_payroll_engine.period.builders import (
    period_request,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_CCNL = "metalmeccanico-federmeccanica"
_LEVEL = "C3"
_YEAR = 2026


def _real_result(
    month: int = 1, opening: PeriodState | None = None
) -> tuple[PeriodResult, PeriodState]:
    """Run a real calculation and return (result, opening_state).

    Returns:
        Tuple of the :class:`PeriodResult` and the
        :class:`PeriodState` that was used as the opening state.
    """
    op = opening or PeriodState.zero()
    req = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=_YEAR, month=month),
        payment_date=date(_YEAR, month, 28),
        ccnl_id=_CCNL,
        level_code=_LEVEL,
        opening_state=op,
    )
    return calculate_period(
        req, repo=bundled_repository(), resolver=bundled_policies()
    ), op


_OPENING = PeriodState.zero()


class TestCreditRecoveryBounds:
    """credit_recovery_bounds: trattamento.recovered is in [0, recognized]."""

    def test_violation_when_recovered_is_negative(self) -> None:
        """credit_recovery_bounds fires when trattamento.recovered is negative.

        A negative recovered value cannot be produced by the engine (which uses
        max(0, ...) when accumulating) but can appear in a synthetic or
        deserialized state with corrupted data.
        """
        neg_tratt = TrattamentoAccount()
        # Corrupt a valid account: the constructor rejects the value itself.
        object.__setattr__(neg_tratt, "recovered", Decimal("-10.00"))  # noqa: PLC2801
        result = _real_result()[0]
        bad_result = type(result)(
            period_id=result.period_id,
            payment_date=result.payment_date,
            period_gross=result.period_gross,
            period_net=result.period_net,
            period_employer_cost=result.period_employer_cost,
            closing_state=replace(
                result.closing_state,
                cash=replace(result.closing_state.cash, trattamento=neg_tratt),
            ),
            pay_items=result.pay_items,
            ledger_entries=result.ledger_entries,
            capability_report=result.capability_report,
            contribution_breakdown=result.contribution_breakdown,
            tax_computation=result.tax_computation,
            benefit_breakdown=result.benefit_breakdown,
            run=result.run,
        )
        violations = reconcile(bad_result, _OPENING).violations
        found = [v for v in violations if v.invariant_id == "credit_recovery_bounds"]
        assert len(found) == 1


class TestReconcileIntegration:
    """reconcile() aggregates all invariant checks into one result."""

    def test_real_result_passes_all_invariants(self) -> None:
        """A genuine calculate_period result satisfies every invariant."""
        result, opening = _real_result()
        r = reconcile(result, opening)
        assert r.ok, f"Unexpected violations: {r.violations}"

    def test_second_period_passes_all_invariants(self) -> None:
        """A second-period result with non-zero opening state also passes."""
        r1, _ = _real_result(month=1)
        r2, op2 = _real_result(month=2, opening=r1.closing_state)
        assert reconcile(r2, op2).ok


# ---------------------------------------------------------------------------
# riconciliazione con frazioni di centesimo → ok=False
# ---------------------------------------------------------------------------


def test_sub_cent_event_amount_reconciles() -> None:
    """Event amounts with sub-cent precision reconcile cleanly.

    period_net is derived from the same ledger entries, so sub-cent amounts
    on both sides of the I9 identity cancel out and reconcile passes.
    """
    welfare_subcent = WelfareEvent(
        event_date=date(_YEAR, 1, 15), amount=Decimal("100.001")
    )
    result = calculate_period(
        period_request(events=(welfare_subcent,)),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    opening = PeriodState.zero()

    r = reconcile(result, opening)
    assert r.ok, f"reconcile must pass even with sub-cent event amount: {r.violations}"
