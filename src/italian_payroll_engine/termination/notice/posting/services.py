"""Decide and post the indemnity of a notice not given."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.models import NoticeIndemnityItem
from italian_payroll_engine.pay_item.services import (
    _require_resolution,
    _treatment_from_resolution,
)
from italian_payroll_engine.termination.notice.band.services import NOTICE

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.termination.notice.services import NoticeTerms

__all__ = ["Inputs", "decided", "post"]

_KIND = "notice_indemnity_item"
_ZERO = Decimal(0)
type Inputs = dict[str, Decimal | str]


def decided(
    terms: NoticeTerms, reason: str, amount: Decimal, inputs: Inputs
) -> CalculationDecision:
    """Return the final decision on the notice of the run.

    Returns:
        The decision, with the clause it is taken by.
    """
    return CalculationDecision(
        capability=NOTICE,
        status=CalculationStatus.FINAL,
        reason_code=reason,
        rule=terms.rule,
        rule_version=terms.rule_version,
        inputs=inputs,
        source=terms.source,
        amount=amount,
    )


def post(
    amount: Decimal,
    terms: NoticeTerms,
    inputs: Inputs,
    ctx: _EventHandlerCtx,
    limitations: tuple[str, ...],
    *,
    tfr: bool,
) -> EventEffect:
    """Return the effect that pays ``amount`` as the indemnity of the notice.

    Returns:
        The pay item, its posting and the bases it enters.
    """
    resolution = _require_resolution(ctx.resolver, _KIND, ctx.context)
    treatment = _treatment_from_resolution(resolution)
    item = NoticeIndemnityItem(
        item_id=ctx.evt_id,
        competence_period=ctx.cp,
        payment_date=ctx.payment_date,
        quantity=Decimal(1),
        amount=amount,
    )
    intent = PostingIntent(
        entry_id=f"notice_{ctx.evt_id}",
        source_item_id=ctx.evt_id,
        pay_item_kind=_KIND,
        account=AccountKind.CASH_EARNINGS,
        amount=amount,
        policy_decision_id=resolution.policy_id,
    )
    inps = amount if treatment.inps else _ZERO
    return EventEffect(
        items=[item],
        intents=[intent],
        inps_delta=inps,
        tfr_delta=terms.in_tfr(amount) if treatment.tfr and tfr else _ZERO,
        apart_inps_delta=inps,
        decisions=[decided(terms, "notice_indemnity_due", amount, inputs)],
        limitations=limitations,
    )
