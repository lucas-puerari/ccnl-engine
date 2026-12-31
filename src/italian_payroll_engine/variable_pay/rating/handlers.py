"""Post ordinary bonus pay plus any contractual top-rating uplift."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.working_time.handlers import _handle_standard

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
    from italian_payroll_engine.variable_pay.inputs import BonusEvent


def handle_rating_bonus(event: BonusEvent, ctx: _EventHandlerCtx) -> EventEffect:
    """Use the floor only for a certified top-rating bonus on a covered date.

    Returns:
        The existing ordinary bonus posting at the individual award plus the
        greater of the floor and the certified local premium.

    Raises:
        InvalidInputError: When the caller requests a premium without a CCNL rule.
    """
    mean = event.positive_rating_mean
    if mean is None:
        return _handle_standard(event, ctx)
    contract = ctx.hourly.ccnl
    work = None if contract is None else contract.work_rules
    rule = None if work is None else work.rating_premium_floor
    if rule is None or event.event_date < rule.valid_from:
        msg = "The agreement does not specify a rating premium on this date"
        raise InvalidInputError(
            msg, field="BonusEvent.positive_rating_mean", feature="bonus"
        )
    floor = money(mean * rule.share)
    premium = max(floor, money(event.local_rating_premium or Decimal(0)))
    settled = replace(event, amount=money(event.amount + premium))
    effect = _handle_standard(settled, ctx)
    effect.decisions.append(
        CalculationDecision(
            capability="bonus",
            status=CalculationStatus.FINAL,
            reason_code="contractual_rating_premium",
            rule=ctx.hourly.rule_of("work_rules.rating_premium_floor"),
            rule_version=ctx.hourly.version,
            inputs={
                "award_before_premium": event.amount,
                "positive_rating_mean": mean,
                "share": rule.share,
                "premium_floor": floor,
            },
            amount=premium,
            source=rule.provenance.location,
        )
    )
    return effect
