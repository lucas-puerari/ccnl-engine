"""Handler of the training hours outside the working time: their pay.

The hours are paid at the hourly base of the worker (the CCNL elements of
the run's chain, an apprentice's own reduced pay, over the CCNL divisor),
with no premium: an ordinary earning in the INPS, IRPEF and TFR bases.
They are not overtime and count toward none of its limits.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.models import OneOffEarning
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import (
    _require_resolution,
    _treatment_from_resolution,
)

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.training.inputs import TrainingHoursEvent
    from italian_payroll_engine.working_time.training.models import PaidTraining

__all__ = ["TRAINING_PAID", "_handle_training_hours"]

#: Reason of the decision on the training hours.
TRAINING_PAID = "training_hours_paid"
_KIND = "one_off_earning"
_FEATURE = "paid_training"
_FIELD = "TrainingHoursEvent"
_ZERO = Decimal(0)


def _rule(ctx: _EventHandlerCtx, apprentice: bool) -> PaidTraining:
    """Return the CCNL rule that pays the training hours of the worker.

    Returns:
        The ``work_rules.paid_training`` rule of the run's CCNL.

    Raises:
        InvalidInputError: When the CCNL pays no training outside the
            working time, or pays only an apprentice's and the worker is not.
    """
    ccnl = ctx.hourly.ccnl
    rules = None if ccnl is None else ccnl.work_rules
    rule = None if rules is None else rules.paid_training
    if rule is None:
        msg = f"{_FIELD}: the CCNL of the run pays no training outside the shift"
        raise InvalidInputError(msg, field=_FIELD, feature=_FEATURE)
    if rule.apprentices_only and not apprentice:
        msg = f"{_FIELD}: the CCNL pays the training outside the shift of apprentices"
        raise InvalidInputError(msg, field=_FIELD, feature=_FEATURE)
    return rule


def _handle_training_hours(
    event: TrainingHoursEvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Pay the training hours outside the shift at the worker's hourly base.

    Returns:
        One earning with its ledger posting, the INPS, IRPEF and TFR deltas,
        and the ``paid_training`` decision.
    """
    rule = _rule(ctx, ctx.hourly.apprentice)
    base = ctx.hourly.base(event.event_date, f"{_FIELD}.hours", _FEATURE)
    amount = money(event.hours * base.rate)
    item_id = f"{ctx.evt_id}_training"
    resolution = _require_resolution(ctx.resolver, _KIND, ctx.context)
    treatment = _treatment_from_resolution(resolution)
    item = OneOffEarning(
        item_id=item_id,
        competence_period=ctx.cp,
        payment_date=ctx.payment_date,
        quantity=event.hours,
        amount=amount,
        source=f"training outside the shift: {event.hours} h at {money(base.rate)}",
    )
    intent = PostingIntent(
        entry_id=f"cash_{item_id}",
        source_item_id=item_id,
        pay_item_kind=_KIND,
        account=AccountKind.CASH_EARNINGS,
        amount=amount,
        policy_decision_id=resolution.policy_id,
    )
    decision = CalculationDecision(
        capability=_FEATURE,
        status=CalculationStatus.FINAL,
        reason_code=TRAINING_PAID,
        rule=ctx.hourly.rule_of("work_rules.paid_training"),
        rule_version=ctx.hourly.version,
        amount=amount,
        inputs={"hours": event.hours, "hourly_base": base.rate},
        source=rule.provenance.location,
    )
    return EventEffect(
        items=[item],
        intents=[intent],
        inps_delta=amount if treatment.inps else _ZERO,
        irpef_delta=amount if treatment.irpef else _ZERO,
        tfr_delta=amount if treatment.tfr else _ZERO,
        decisions=[decision],
    )
