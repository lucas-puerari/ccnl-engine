"""What a run withholds because an insurer already paid it."""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import AbsenceDeduction
from italian_payroll_engine.pay_item.services import (
    _make_entry,
    _require_resolution,
    _treatment_from_resolution,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.total.handlers import _EventTotals
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["WithheldRatei", "withholding"]

_ZERO = Decimal(0)
#: Kind whose treatment the withholding follows, as the pay of a sick day.
_KIND = "sickness_item"


@dataclass(frozen=True)
class WithheldRatei:
    """What the run withholds, and what it takes out of the totals."""

    items: tuple[PayItem, ...] = ()
    entries: tuple[LedgerEntry, ...] = ()
    inps: Decimal = _ZERO
    tfr: Decimal = _ZERO
    irpef: Decimal = _ZERO
    decisions: tuple[CalculationDecision, ...] = ()
    issues: tuple[CalculationIssue, ...] = ()

    def added_to(self, totals: _EventTotals) -> _EventTotals:
        """Return ``totals`` less the amounts withheld, with the decision.

        Returns:
            A copy of ``totals``.
        """
        return replace(
            totals,
            inps_base=totals.inps_base - self.inps,
            tfr_base=totals.tfr_base - self.tfr,
            irpef_base=totals.irpef_base - self.irpef,
            decisions=totals.decisions + self.decisions,
            issues=totals.issues + self.issues,
        )


def withholding(
    ctx: RunContext, code: str, amount: Decimal, source: str, rule: str
) -> WithheldRatei:
    """Return the deduction of ``amount`` an insurer already paid.

    Args:
        ctx: The run.
        code: Prefix of the item id and of the reason of the decision.
        amount: What is withheld.
        source: What it stands for, in words.
        rule: Path of the clause in the CCNL file.

    Returns:
        The item, its entry and decision, out of the bases a sick day's pay
        enters.
    """
    resolution = _require_resolution(ctx.resolver, _KIND, ctx.policy_context)
    treatment = _treatment_from_resolution(resolution)
    item_id = f"{code}_{ctx.run_id}"
    payment = ctx.contract.tctx.payment
    item = AbsenceDeduction(
        item_id=item_id,
        competence_period=ctx.cp,
        payment_date=payment,
        quantity=Decimal(1),
        amount=amount,
        absence_days=_ZERO,
        source=source,
    )
    entry = _make_entry(
        item_id,
        item_id,
        item.kind,
        ctx.cp,
        payment,
        AccountKind.EMPLOYEE_DEDUCTIONS,
        amount,
        policy_id=resolution.policy_id,
    )
    decision = CalculationDecision(
        capability="sickness",
        status=CalculationStatus.FINAL,
        reason_code=f"{code}_withheld",
        rule=f"ccnl/{ctx.contract.ccnl.meta.ccnl_id}:{rule}",
        rule_version=str(ctx.fiscal_year),
        amount=-amount,
    )
    return WithheldRatei(
        items=(item,),
        entries=(entry,),
        inps=amount if treatment.inps else _ZERO,
        tfr=amount if treatment.tfr else _ZERO,
        irpef=amount if treatment.irpef else _ZERO,
        decisions=(decision,),
    )
