"""The extra-month settlement of one run, with the fourteenth offset."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.extra_month.advance.rules import advance_adjustment
from italian_payroll_engine.extra_month.offset.services import (
    offset_terms,
    with_offset_issue,
)
from italian_payroll_engine.extra_month.settlement.services import settle_extra_months
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import ExtraMonthEarning
from italian_payroll_engine.pay_item.services import (
    _make_entry,
    _require_resolution,
    _treatment_from_resolution,
)

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.extra_month.settlement.services import (
        ExtraMonthSettlement,
    )
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["run_settlement"]


def run_settlement(
    ctx: RunContext, chains: tuple[MonthlyPayChain, ...] = ()
) -> ExtraMonthSettlement:
    """Settle the extra months the run liquidates.

    The pre-existing extra month of the worker is credited against the
    fourteenth where the CCNL says so, and an unknown amount adds its
    missing-fact issue.  ``chains`` holds the pay of each settlement when
    a window is valued at other terms than the run (see
    :func:`~italian_payroll_engine.period.context.request.window_terms.services.window_chains`).

    Returns:
        The settlement of the run.
    """
    settlement = settle_extra_months(
        ctx.settlements,
        ctx.ratei_chain,
        ctx.cp,
        ctx.contract.tctx.payment,
        ctx.run_id,
        ctx.resolver,
        ctx.policy_context,
        *offset_terms(ctx),
        chains=chains,
    )
    return with_offset_issue(with_advance_adjustment(settlement, ctx), ctx)


def with_advance_adjustment(
    settlement: ExtraMonthSettlement, ctx: RunContext
) -> ExtraMonthSettlement:
    """Post the signed adjustment as extra-month earnings on the closing payslip.

    Returns:
        The settlement with the adjustment and its contribution and tax bases.
    """
    gross, tfr = advance_adjustment(ctx)
    if not gross:
        return settlement
    kind = "extra_month_earning"
    item_id = f"extra_month_fourteenth_adjustment_{ctx.run_id}"
    payment = ctx.contract.tctx.payment
    resolution = _require_resolution(ctx.resolver, kind, ctx.policy_context)
    treatment = _treatment_from_resolution(resolution)
    item = ExtraMonthEarning(
        item_id=item_id,
        competence_period=ctx.cp,
        payment_date=payment,
        quantity=Decimal(1),
        amount=gross,
        month_number=14,
        source="extra-month advance reconciliation",
    )
    entry = _make_entry(
        item_id,
        item_id,
        kind,
        ctx.cp,
        payment,
        AccountKind.CASH_EARNINGS,
        gross,
        policy_id=resolution.policy_id,
    )
    return replace(
        settlement,
        items=(*settlement.items, item),
        entries=(*settlement.entries, entry),
        inps_base=settlement.inps_base + (gross if treatment.inps else 0),
        tfr_base=settlement.tfr_base + (tfr if treatment.tfr else 0),
        irpef_base=settlement.irpef_base + (gross if treatment.irpef else 0),
    )
