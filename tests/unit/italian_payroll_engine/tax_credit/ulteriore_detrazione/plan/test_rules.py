"""Check recovery postings against the balance of a running deduction plan."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.balance.obligation.models import ULTERIORE_RECOVERY
from italian_payroll_engine.tax_credit.recovery.models import (
    InstallmentRun,
    RecoveryPlan,
)
from italian_payroll_engine.tax_credit.ulteriore_detrazione.plan.rules import (
    post_running_plan,
)
from italian_payroll_engine.tax_credit.ulteriore_detrazione.rules import (
    UlterioreSettlement,
)


@pytest.mark.parametrize(
    ("balance", "final", "reason", "outcome", "posted", "posting_reason", "deferred"),
    [
        (
            120,
            False,
            "overpayment_recovered_at_termination",
            "overpayment_recovered",
            20,
            "installment_posted_adjustment_run",
            120,
        ),
        (
            119,
            False,
            "settled_at_conguaglio",
            "settled_at_conguaglio",
            119,
            "recovery_absorbed_by_conguaglio",
            0,
        ),
        (
            140,
            True,
            "overpayment_recovered_at_termination",
            "overpayment_recovered_at_termination",
            140,
            "settled_at_termination",
            0,
        ),
    ],
)
def test_running_plan_keeps_only_the_deferral_that_fits_the_balance(
    balance: int,
    final: bool,
    reason: str,
    outcome: str,
    posted: int,
    posting_reason: str,
    deferred: int,
) -> None:
    """After €60 paid, €140 remains and its next €20 leaves exactly €120."""
    plan = RecoveryPlan(ULTERIORE_RECOVERY, Decimal(200), Decimal(20), 10, 3)
    amount = Decimal(21 if reason == "settled_at_conguaglio" else -80)
    settlement = UlterioreSettlement(amount, Decimal(100), reason)
    result = post_running_plan(
        Decimal(balance),
        settlement,
        plan,
        InstallmentRun(final=final, adjustment=not final),
    )

    assert (result.amount, result.due, result.reason) == (amount, Decimal(100), outcome)
    assert (result.residual_before, result.deferred) == (
        Decimal(140),
        Decimal(deferred),
    )
    assert result.installment is not None
    assert (result.installment.amount, result.installment.reason) == (
        Decimal(posted),
        posting_reason,
    )
    assert result.installment.remaining == result.plan
    if deferred:
        assert result.plan is not None
        assert (result.plan.installments_posted, result.plan.residual) == (
            4,
            Decimal(120),
        )
    else:
        assert result.plan is None
