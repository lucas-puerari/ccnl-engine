"""Handler of the hours worked in hardship: their percentages in cash.

Each share of the block (:func:`~italian_payroll_engine.compensation.hardship.rules.
hardship_parts`) is an earning of its hours times the hourly base of the
CCNL elements (Edilizia Art. 24 point 3) times the share, in the INPS and
IRPEF bases and, for a condition the CCNL names, the TFR base.  The
earning is outside the pay chain, so it has no incidence on the
percentages of the hours worked (Edilizia Art. 18: the 18.5% "non va
inoltre computata su: le indennità per lavori speciali disagiati").
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.hardship.rules import (
    hardship_base,
    hardship_parts,
)
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.facade import HourlyPercentageEarning
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import (
    _require_resolution,
    _treatment_from_resolution,
)
from italian_payroll_engine.variable_pay.piecework.element.rules import (
    with_contractual_profit,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.hardship.inputs import HardshipWorkEvent
    from italian_payroll_engine.compensation.hardship.models import HardshipAllowances
    from italian_payroll_engine.pay_item.facade import PayItem

__all__ = ["HARDSHIP_PAID", "_handle_hardship_work"]

#: Reason of the decision on the hours worked in hardship.
HARDSHIP_PAID = "hardship_allowance_paid"
_KIND = "hourly_percentage_earning"
_FEATURE = "hardship_allowance"
_ZERO = Decimal(0)


def _rules(
    ctx: _EventHandlerCtx,
) -> tuple[HardshipAllowances, CCNL, MonthlyPayChain]:
    """Return the hardship percentages of the CCNL of the run.

    Returns:
        The CCNL ``hourly_pay.hardship``, the CCNL and the full-time chain.

    Raises:
        InvalidInputError: When the CCNL pays no hardship percentage, or the
            run has no pay chain to base them on.
    """
    ccnl, chain = ctx.hourly.ccnl, ctx.hourly.chain
    spec = None if ccnl is None else ccnl.parameters.hourly_pay
    rules = None if ccnl is None else ccnl.parameters.hardship
    if rules is None and spec is not None:
        rules = spec.hardship
    if ccnl is None or rules is None or chain is None:
        msg = "HardshipWorkEvent: the CCNL of the run pays no hardship percentage"
        raise InvalidInputError(msg, field="HardshipWorkEvent", feature=_FEATURE)
    return rules, ccnl, chain


def _handle_hardship_work(
    event: HardshipWorkEvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Pay the shares of the hours worked in hardship.

    Returns:
        One earning per share with its ledger posting, the INPS, IRPEF and
        TFR deltas, and the ``hardship_allowance`` decision.
    """
    rules, ccnl, chain = _rules(ctx)
    terms = ctx.hourly
    day = event.event_date
    divisor = ccnl.parameters.hourly_divisor.value_at(day)
    counted = with_contractual_profit(chain, ccnl, terms.level_code, terms.roles, day)
    base = hardship_base(rules, counted, divisor, day)
    parts = hardship_parts(rules, event, terms.work_province)
    resolution = _require_resolution(ctx.resolver, _KIND, ctx.context)
    treatment = _treatment_from_resolution(resolution)
    items: list[PayItem] = []
    intents: list[PostingIntent] = []
    total = tfr = _ZERO
    for part in parts:
        amount = money(part.hours * base * part.rate)
        item_id = f"{ctx.evt_id}_{part.item.code}"
        items.append(
            HourlyPercentageEarning(
                item_id=item_id,
                competence_period=ctx.cp,
                payment_date=ctx.payment_date,
                quantity=part.hours,
                amount=amount,
                source=f"{part.item.description}: {part.rate} of {money(base)}",
            )
        )
        intents.append(
            PostingIntent(
                entry_id=f"cash_{item_id}",
                source_item_id=item_id,
                pay_item_kind=_KIND,
                account=AccountKind.CASH_EARNINGS,
                amount=amount,
                policy_decision_id=resolution.policy_id,
            )
        )
        total += amount
        tfr += amount if part.item.tfr_relevant else _ZERO
    rule_path = "hardship" if ccnl.parameters.hardship else "hourly_pay.hardship"
    decision = CalculationDecision(
        capability=_FEATURE,
        status=CalculationStatus.FINAL,
        reason_code=HARDSHIP_PAID,
        rule=f"{terms.ruleset}:{rule_path}",
        rule_version=terms.version,
        amount=total,
        inputs={
            "hours": event.hours,
            "paid_hours": ",".join(str(p.hours) for p in parts),
            "hourly_base": base,
            "conditions": ",".join(p.item.code for p in parts),
            "rates": ",".join(str(p.rate) for p in parts),
        },
        source=rules.provenance.location,
    )
    return EventEffect(
        items=items,
        intents=intents,
        inps_delta=total if treatment.inps else _ZERO,
        irpef_delta=total if treatment.irpef else _ZERO,
        tfr_delta=tfr if treatment.tfr else _ZERO,
        decisions=[decision],
    )
