"""Account transition of the somma esente: what a run pays or recovers.

Before the conguaglio a run pays the percentage applied to the income it
pays (AdE circ. 4/E/2025 par. 1.2), capped at what is still due, and never
recovers.  At the conguaglio the balance
between the annual due and the net paid is settled: an amount not due is
recovered in full up to 60 EUR and otherwise in ten equal installments
(L. 207/2024 art. 1 c. 7), both measured after the ulteriore detrazione the run
gives (:mod:`~italian_payroll_engine.tax_credit.recovery.rules`), in full on the last
run of
the employment (AdE circ. 4/E/2025 par. 1.2).
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.balance.obligation.models import SOMMA_ESENTE_RECOVERY
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.tax_credit.recovery.rules import (
    SINGLE_RECOVERY_LIMIT,
    open_plan,
)

if TYPE_CHECKING:
    from italian_payroll_engine.tax_credit.account.models import SommaEsenteAccount
    from italian_payroll_engine.tax_credit.recovery.models import (
        InstallmentRun,
        RecoveryPlan,
    )
    from italian_payroll_engine.withholding.schedule.models import WithholdingPosition

__all__ = ["Settlement", "settle"]

_ZERO = Decimal(0)


@dataclass(frozen=True)
class Settlement:
    """Amount of a run, its reason and the recovery still running after it.

    Attributes:
        amount: Signed amount: positive paid, negative recovered.
        reason: Reason code of the run.
        plan: Installments still to post after the run, if any.
        compensated: Part of an excess set against the ulteriore detrazione the
            run gives.
    """

    amount: Decimal
    reason: str
    plan: RecoveryPlan | None = None
    compensated: Decimal = _ZERO


def _installment(plan: RecoveryPlan, run: InstallmentRun) -> Settlement:
    """Post what ``run`` recovers of ``plan``.

    Returns:
        The negative amount recovered and the plan still running after it.
    """
    posted = plan.post(run)
    return Settlement(-posted.amount, posted.reason, posted.remaining)


def _recover(excess: Decimal, run: InstallmentRun, deduction: Decimal) -> Settlement:
    """Recover an ``excess`` found at the conguaglio (L. 207/2024 art. 1 c. 7).

    Returns:
        The full excess when the rule of
        :func:`~italian_payroll_engine.tax_credit.recovery.rules.open_plan` opens no
        plan or on
        the final run of the employment; otherwise what the ``deduction`` of the
        run compensates and the first of ten equal installments of the rest,
        with the plan of the others.
    """
    compensated = min(excess, max(deduction, _ZERO))
    if run.final and excess > SINGLE_RECOVERY_LIMIT:
        reason = "overpayment_recovered_at_termination"
        return Settlement(-excess, reason, compensated=compensated)
    plan = open_plan(SOMMA_ESENTE_RECOVERY, excess, deduction)
    if plan is None or run.final:
        return Settlement(-excess, "overpayment_recovered", compensated=compensated)
    posted = plan.post(run)
    return Settlement(
        -(excess - plan.original_amount + posted.amount),
        "overpayment_recovery_opened",
        posted.remaining,
        compensated,
    )


def settle(
    annual: Decimal,
    period: Decimal,
    withholding: WithholdingPosition,
    account: SommaEsenteAccount,
    plan: RecoveryPlan | None,
    run: InstallmentRun,
    deduction: Decimal = _ZERO,
) -> Settlement:
    """Decide the amount of the run.

    ``deduction`` is the balance of the ulteriore detrazione the run settles.
    A running recovery holds only while its residual is the excess still paid:
    an adjustment run that changes the annual due settles the year again.

    Returns:
        The installment of a running recovery, its residual on the final
        run; at the conguaglio the balance between the annual due and the
        net paid, recovered when negative; before it ``period``, the
        percentage applied to the income of the run, capped at what is
        still due.
    """
    balance = money(annual) - account.net
    settles = withholding.remaining == 1
    if plan is not None and not (settles and plan.residual != -balance):
        return _installment(plan, run)
    if settles:
        if balance < _ZERO:
            return _recover(-balance, run, deduction)
        return Settlement(amount=balance, reason="settled_at_conguaglio")
    if balance < _ZERO:
        return Settlement(amount=_ZERO, reason="overpayment_pending_conguaglio")
    share = min(period, balance)
    return Settlement(amount=share, reason="share_paid" if share else "not_due")
