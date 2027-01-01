"""Transition violations identify broken counters and carried recoveries."""

from dataclasses import replace
from decimal import Decimal

from italian_payroll_engine.balance.obligation.models import (
    EmploymentObligations,
    RecoveryObligation,
    carried_item_id,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.reconciliation.transition.validators import (
    _expected_step,
    check_carried_recovery_advance,
    check_run_counters,
)
from italian_payroll_engine.reconciliation.types import InvariantCode
from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan
from tests.unit.italian_payroll_engine.reconciliation.builders import (
    OPENING,
    RUN_ID,
    ResultBuilder,
    ledger_entry,
)


def test_missing_competence_run_reports_counter_violation() -> None:
    """The closing accrual must append the run once."""
    result = ResultBuilder().build()
    opening = replace(OPENING, accrual=result.closing_state.accrual)
    (violation,) = check_run_counters(result, opening)
    assert violation.invariant_id == InvariantCode.RUN_COUNTERS_ADVANCE
    assert violation.message == f"competence run '{RUN_ID}' not closed once"


def test_missing_payment_reports_counter_violation() -> None:
    """The closing cash state must append the payment once."""
    result = ResultBuilder().build()
    cash = replace(result.closing_state.cash, payments=())
    result = replace(result, closing_state=replace(result.closing_state, cash=cash))
    (violation,) = check_run_counters(result, OPENING)
    assert violation.invariant_id == InvariantCode.RUN_COUNTERS_ADVANCE
    assert violation.message == f"payment of run '{RUN_ID}' not closed once"


def test_wrong_carried_installment_reports_expected_and_actual() -> None:
    """A 120 euro plan over ten installments requires 12, not 7 euros."""
    plan = RecoveryPlan("somma_esente", Decimal(120), Decimal(12), 10, 0)
    obligation = RecoveryObligation(2025, plan)
    opening = replace(
        OPENING,
        cash=replace(
            OPENING.cash, obligations=EmploymentObligations(recoveries=(obligation,))
        ),
    )
    entry = ledger_entry(
        "recovery", AccountKind.CREDIT_RECOVERIES, Decimal(7)
    ).model_copy(update={"entry_id": carried_item_id(obligation, str(RUN_ID))})
    result = ResultBuilder(ledger_entries=(entry,)).build()
    advanced = replace(obligation, plan=replace(plan, installments_posted=1))
    cash = replace(
        result.closing_state.cash,
        obligations=EmploymentObligations(recoveries=(advanced,)),
    )
    result = replace(result, closing_state=replace(result.closing_state, cash=cash))
    (violation,) = check_carried_recovery_advance(result, opening)
    assert violation.invariant_id == InvariantCode.CARRIED_RECOVERY_ADVANCE
    assert violation.expected == Decimal(12)
    assert violation.actual == Decimal(7)
    assert violation.message == (
        "carried recovery of 2025 did not post its installment 12"
    )


def test_unadvanced_carried_recovery_reports_violation() -> None:
    """Posting an installment also advances the closing recovery plan."""
    plan = RecoveryPlan("somma_esente", Decimal(120), Decimal(12), 10, 0)
    obligation = RecoveryObligation(2025, plan)
    obligations = EmploymentObligations(recoveries=(obligation,))
    opening = replace(OPENING, cash=replace(OPENING.cash, obligations=obligations))
    entry = ledger_entry(
        "recovery", AccountKind.CREDIT_RECOVERIES, Decimal(12)
    ).model_copy(update={"entry_id": carried_item_id(obligation, str(RUN_ID))})
    result = ResultBuilder(ledger_entries=(entry,)).build()
    cash = replace(result.closing_state.cash, obligations=obligations)
    result = replace(result, closing_state=replace(result.closing_state, cash=cash))
    (violation,) = check_carried_recovery_advance(result, opening)
    assert violation.invariant_id == InvariantCode.CARRIED_RECOVERY_ADVANCE
    assert violation.message == "carried recoveries not advanced by one installment"


def test_a_full_carried_recovery_clears_the_plan_on_termination() -> None:
    """The residual is 120 less three 12-euro installments; nothing is carried."""
    plan = RecoveryPlan("somma_esente", Decimal(120), Decimal(12), 10, 3)
    obligation = RecoveryObligation(2025, plan)
    residual = Decimal(120 - 3 * 12)
    assert _expected_step(obligation, residual) == (residual, None)
    assert _expected_step(obligation, Decimal(12)) == (
        Decimal(12),
        replace(obligation, plan=replace(plan, installments_posted=4)),
    )
