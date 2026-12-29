"""Handler of a call back after the working hours: the hours the CCNL adds.

They are paid at the normal hourly base of the worker, with no premium, on top
of the overtime worked.  They are hours paid and not worked: they count toward
no limit of the overtime.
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
from italian_payroll_engine.pay_item.models import OvertimeEarning
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import (
    _require_resolution,
    _treatment_from_resolution,
)

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.call_back.inputs import CallBackEvent
    from italian_payroll_engine.working_time.call_back.models import CallBack

__all__ = ["CALL_BACK_PAID", "_handle_call_back"]

#: Reason of the decision on a call back.
CALL_BACK_PAID = "call_back_paid"
_KIND = "overtime_earning"
_FEATURE = "overtime"
_FIELD = "CallBackEvent"
_ZERO = Decimal(0)


def _rule(ctx: _EventHandlerCtx) -> CallBack:
    """Return the rule of the run's CCNL.

    Returns:
        ``work_rules.call_back``.

    Raises:
        InvalidInputError: When the CCNL adds nothing for a call back.
    """
    ccnl = ctx.hourly.ccnl
    rules = None if ccnl is None else ccnl.work_rules
    rule = None if rules is None else rules.call_back
    if rule is None:
        msg = f"{_FIELD}: the CCNL of the run has no rule for a call after the hours"
        raise InvalidInputError(msg, field=_FIELD, feature=_FEATURE)
    return rule


def _handle_call_back(event: CallBackEvent, ctx: _EventHandlerCtx) -> EventEffect:
    """Pay the hours the CCNL adds to the overtime of a sudden call.

    Returns:
        One earning with its ledger posting, the bases of an occasional
        overtime, and the ``overtime`` decision.
    """
    rule = _rule(ctx)
    base = ctx.hourly.base(event.event_date, f"{_FIELD}.event_date", _FEATURE)
    hours = rule.night_hours if event.at_night else rule.day_hours
    amount = money(hours * base.rate)
    item_id = f"{ctx.evt_id}_call_back"
    resolution = _require_resolution(ctx.resolver, _KIND, ctx.context)
    treatment = _treatment_from_resolution(resolution)
    item = OvertimeEarning(
        item_id=item_id,
        competence_period=ctx.cp,
        payment_date=ctx.payment_date,
        quantity=hours,
        amount=amount,
        source=f"call after the working hours: {hours} h at {money(base.rate)}",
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
        reason_code=CALL_BACK_PAID,
        rule=ctx.hourly.rule_of("work_rules.call_back"),
        rule_version=ctx.hourly.version,
        amount=amount,
        inputs={"hours": hours, "hourly_base": base.rate},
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
