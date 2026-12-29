"""Handler of the pay of an absent member shared by the crew.

It is pay of the work done, owed by the CCNL whenever the case occurs: it
enters the INPS, IRPEF and TFR bases.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING, Final

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.handlers import (
    EventEffect,
    _EventHandlerCtx,
    _treatment_deltas,
)
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.models import BonusEarning
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import (
    _require_resolution,
    _treatment_from_resolution,
)
from italian_payroll_engine.variable_pay.crew.inputs import FEATURE

if TYPE_CHECKING:
    from italian_payroll_engine.variable_pay.crew.inputs import AbsentTeammateEvent

__all__ = ["CREW_SHARE_PAID", "_handle_absent_teammate"]

#: Reason of the decision on the share of the worker.
CREW_SHARE_PAID = "crew_share_paid"
_KIND: Final = "commission_earning"


def _handle_absent_teammate(
    event: AbsentTeammateEvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Pay the worker's part of the day of the absent member.

    Returns:
        The earning, its posting, the deltas and the decision.

    Raises:
        MissingRuleError: When the CCNL has no such clause for the
            sub-sector of the employer.
    """
    ccnl = ctx.hourly.ccnl
    work = None if ccnl is None else ccnl.work_rules
    rule = None if work is None else work.crew_cover
    if rule is None:
        msg = (
            f"the CCNL ({ctx.hourly.ruleset}) shares no pay of an absent member "
            "of the crew for this EmployerProfile.subsector"
        )
        raise MissingRuleError(msg, as_of=event.event_date, feature=FEATURE)
    amount = money(event.absent_pay / event.sharers)
    resolution = _require_resolution(ctx.resolver, _KIND, ctx.context)
    item = BonusEarning(
        item_id=f"{ctx.evt_id}_crew_share",
        competence_period=ctx.cp,
        payment_date=ctx.payment_date,
        quantity=Decimal(1),
        amount=amount,
        kind=_KIND,
        source="share of the pay of an absent member of the crew",
    )
    inps, tfr, irpef = _treatment_deltas(_treatment_from_resolution(resolution), amount)
    decision = CalculationDecision(
        capability=FEATURE,
        status=CalculationStatus.FINAL,
        reason_code=CREW_SHARE_PAID,
        rule=f"{ctx.hourly.ruleset}:work_rules.crew_cover",
        rule_version=ctx.hourly.version,
        amount=amount,
        inputs={"absent_pay": event.absent_pay, "sharers": Decimal(event.sharers)},
        source=rule.provenance.location,
    )
    return EventEffect(
        items=[item],
        intents=[
            PostingIntent(
                entry_id=f"cash_{item.item_id}",
                source_item_id=item.item_id,
                pay_item_kind=_KIND,
                account=AccountKind.CASH_EARNINGS,
                amount=amount,
                policy_decision_id=resolution.policy_id,
            )
        ],
        inps_delta=inps,
        tfr_delta=tfr,
        irpef_delta=irpef,
        decisions=[decision],
    )
