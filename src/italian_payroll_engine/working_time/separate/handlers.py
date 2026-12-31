"""Handler of the work done apart from the normal hours.

The hours worked, or the minimum of the clause when they are fewer, are paid at
the normal hourly base of the worker with the premium of the clause.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import rule_scope
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.models import OvertimeEarning
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import (
    _require_resolution,
    _treatment_from_resolution,
)

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.separate.inputs import SeparateWorkEvent
    from italian_payroll_engine.working_time.separate.models import SeparateWorkRate

__all__ = ["SEPARATE_WORK_PAID", "_handle_separate_work"]

#: Reason of the decision on a piece of separate work.
SEPARATE_WORK_PAID = "separate_work_paid"
_KIND = "overtime_earning"
_FEATURE = "overtime"
_FIELD = "SeparateWorkEvent"
_ZERO = Decimal(0)


def _rate(event: SeparateWorkEvent, ctx: _EventHandlerCtx) -> SeparateWorkRate:
    """Return the rate of the run's CCNL for the work.

    Returns:
        The rate of ``work_rules.separate_work`` for the kind and the time.

    Raises:
        MissingRuleError: When the CCNL sets none.
    """
    ccnl = ctx.hourly.ccnl
    rules = None if ccnl is None or ccnl.work_rules is None else ccnl.work_rules
    clause = None if rules is None else rules.separate_work
    rate = None if clause is None else clause.rate_of(event.kind, event.time)
    if rate is None or (
        rate.levels is not None and ctx.hourly.level_code not in rate.levels
    ):
        msg = f"the CCNL of the run sets no pay for {event.kind} by {event.time}"
        raise MissingRuleError(
            msg,
            as_of=event.event_date,
            feature=_FEATURE,
            ruleset=ctx.hourly.ruleset,
            remediation="state the hours as an OvertimeEvent",
        )
    return rate


def _hourly_terms(
    clause: SeparateWorkRate, event: SeparateWorkEvent, ctx: _EventHandlerCtx
) -> tuple[Decimal, Decimal, str]:
    """Resolve the hourly terms of the selected clause.

    Returns:
        The hourly base, premium and display rate.
    """
    with rule_scope(ruleset=ctx.hourly.ruleset, feature=_FEATURE):
        rate = clause.rate.value_at(event.event_date)
    if clause.fixed_per_hour:
        return rate, _ZERO, f"{rate} per hour"
    base = ctx.hourly.base(event.event_date, f"{_FIELD}.event_date", _FEATURE)
    return base.rate, rate, f"{money(base.rate)} and {rate:.0%}"


def _handle_separate_work(
    event: SeparateWorkEvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Pay a piece of work done apart from the normal hours.

    Returns:
        One earning with its ledger posting, the bases of an overtime and
        the ``overtime`` decision.
    """
    clause = _rate(event, ctx)
    base, rate, display_rate = _hourly_terms(clause, event, ctx)
    hours = max(event.hours, clause.minimum_hours or _ZERO)
    amount = max(money(hours * base * (1 + rate)), clause.minimum_amount or _ZERO)
    item_id = f"{ctx.evt_id}_{event.kind}"
    resolution = _require_resolution(ctx.resolver, _KIND, ctx.context)
    treatment = _treatment_from_resolution(resolution)
    item = OvertimeEarning(
        item_id=item_id,
        competence_period=ctx.cp,
        payment_date=ctx.payment_date,
        quantity=hours,
        amount=amount,
        source=f"{event.kind}: {hours} h at {display_rate}",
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
        reason_code=SEPARATE_WORK_PAID,
        rule=ctx.hourly.rule_of("work_rules.separate_work"),
        rule_version=ctx.hourly.version,
        amount=amount,
        inputs={
            "hours_worked": event.hours,
            "hours_paid": hours,
            "hourly_base": base,
            "rate": rate,
            **(
                {"minimum_amount": clause.minimum_amount}
                if clause.minimum_amount is not None
                else {}
            ),
        },
        source=clause.provenance.location,
    )
    return EventEffect(
        items=[item],
        intents=[intent],
        inps_delta=amount if treatment.inps else _ZERO,
        irpef_delta=amount if treatment.irpef else _ZERO,
        tfr_delta=amount if treatment.tfr else _ZERO,
        decisions=[decision],
    )
