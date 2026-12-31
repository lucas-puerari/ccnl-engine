"""The pay item, ledger entry and decision of a holiday quota on a Sunday."""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import FixedAllowanceEarning
from italian_payroll_engine.pay_item.services import (
    _make_entry,
    _require_resolution,
    _treatment_from_resolution,
)

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.event.total.handlers import _EventTotals
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["CAPABILITY", "SundayHoliday", "decision", "posted"]

#: Capability of the holiday falling on a Sunday.
CAPABILITY = "sunday_holiday"
_KIND = "fixed_allowance_earning"
_RULE = "law/sunday-holiday:l260-1949-art5"
_ZERO = Decimal(0)


@dataclass(frozen=True)
class SundayHoliday:
    """The further quota of the run and what it adds to the totals."""

    items: tuple[PayItem, ...] = ()
    entries: tuple[LedgerEntry, ...] = ()
    amount: Decimal = _ZERO
    taxed: tuple[bool, bool, bool] = (False, False, False)
    decisions: tuple[CalculationDecision, ...] = ()
    issues: tuple[CalculationIssue, ...] = ()
    #: Part of ``amount`` measured on the elements the TFR leaves out.
    outside_tfr: Decimal = _ZERO

    def plus(self, other: SundayHoliday) -> SundayHoliday:
        """Return the two quotas of the run together.

        Returns:
            The items, entries, amounts, decisions and notices of both,
            taxed as the one that pays (both are the same kind of item).
        """
        return SundayHoliday(
            items=self.items + other.items,
            entries=self.entries + other.entries,
            amount=self.amount + other.amount,
            taxed=self.taxed if self.items else other.taxed,
            decisions=self.decisions + other.decisions,
            issues=self.issues + other.issues,
            outside_tfr=self.outside_tfr + other.outside_tfr,
        )

    def added_to(self, totals: _EventTotals) -> _EventTotals:
        """Return ``totals`` with the quota in its bases and its decision.

        Returns:
            A copy of ``totals``.
        """
        inps, tfr, irpef = (self.amount if t else _ZERO for t in self.taxed)
        return replace(
            totals,
            inps_base=totals.inps_base + inps,
            tfr_base=totals.tfr_base + (tfr - self.outside_tfr if tfr else tfr),
            irpef_base=totals.irpef_base + irpef,
            decisions=totals.decisions + self.decisions,
            issues=totals.issues + self.issues,
        )


def decision(
    ctx: RunContext, reason: str, inputs: dict[str, Decimal | str], amount: Decimal
) -> CalculationDecision:
    """Return the decision of the quota of the run.

    Returns:
        A final decision of the capability, citing the law of the clause.
    """
    return CalculationDecision(
        capability=CAPABILITY,
        status=CalculationStatus.FINAL,
        reason_code=reason,
        rule=_RULE,
        rule_version=str(ctx.fiscal_year),
        inputs=inputs,
        amount=amount,
    )


def posted(
    ctx: RunContext,
    item: tuple[str, Decimal, Decimal, str],
    reason: str,
    inputs: dict[str, Decimal | str],
) -> SundayHoliday:
    """Return the earning, entry and decision of a quota.

    ``item`` is the item id suffix, the quantity, the amount and the source.

    Returns:
        The quota posted as a fixed allowance of the month.
    """
    suffix, quantity, amount, source = item
    resolution = _require_resolution(ctx.resolver, _KIND, ctx.policy_context)
    treatment = _treatment_from_resolution(resolution)
    item_id = f"{suffix}_{ctx.run_id}"
    payment = ctx.contract.tctx.payment
    earning = FixedAllowanceEarning(
        item_id=item_id,
        competence_period=ctx.cp,
        payment_date=payment,
        quantity=quantity,
        amount=amount,
        source=source,
    )
    entry = _make_entry(
        item_id,
        item_id,
        _KIND,
        ctx.cp,
        payment,
        AccountKind.CASH_EARNINGS,
        amount,
        policy_id=resolution.policy_id,
    )
    return SundayHoliday(
        items=(earning,),
        entries=(entry,),
        amount=amount,
        taxed=(treatment.inps, treatment.tfr, treatment.irpef),
        decisions=(decision(ctx, reason, inputs, amount),),
    )
