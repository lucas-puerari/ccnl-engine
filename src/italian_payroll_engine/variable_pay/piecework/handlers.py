"""Handler of the piecework: the profit, topped up to the minimum of the CCNL.

The profit is pay of the period: it enters the INPS and IRPEF bases and, being
no occasional sum, the TFR base (art. 2120 c. 2 c.c.), but for a CCNL that leaves it
out.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING, Final

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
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
from italian_payroll_engine.variable_pay.piecework.inputs import FEATURE
from italian_payroll_engine.variable_pay.piecework.rules import (
    piecework_floor,
    piecework_rules,
)
from italian_payroll_engine.variable_pay.tfr.rules import piecework_in_tfr

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.variable_pay.piecework.inputs import PieceworkEvent
    from italian_payroll_engine.variable_pay.piecework.models import PieceworkRules
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

__all__ = [
    "ADVANCES_EXCEED_JOB",
    "OTHER_TABLE",
    "PIECEWORK_AVERAGE",
    "PIECEWORK_PAID",
    "PIECEWORK_TOPPED_UP",
    "_handle_piecework",
]

#: Reason of the decision on a profit at or above the least one.
PIECEWORK_PAID = "piecework_paid"
#: Reason of the decision on a profit brought up to the least one.
PIECEWORK_TOPPED_UP = "piecework_topped_up"
#: Reason of the decision on hours that hold the average profit.
PIECEWORK_AVERAGE = "piecework_average_paid"
_KIND: Final = "commission_earning"
_ZERO = Decimal(0)
#: Notice of advances higher than what a job counted at its end is due.
ADVANCES_EXCEED_JOB = "piecework_advances_exceed_job"
#: Notice of another table of minimum profits the worker may be under.
OTHER_TABLE = "piecework_other_minimum"
#: Excess the rounding of the advances to the cent can make.
_ROUNDING = Decimal(1)


def _excess_notice(advanced: Decimal, due: Decimal) -> list[CalculationIssue]:
    """Return the notice of advances higher than what the job is due.

    Returns:
        A notice that does not block, the excess being left to the worker;
        none within a euro, which the cents of the periods can make.
    """
    excess = advanced - due
    if excess <= _ROUNDING:
        return []
    message = (
        f"the advances of the job exceed what is due for it by {excess}: the "
        "CCNL does not say how the excess is taken back, and the run does not"
    )
    return [
        CalculationIssue(
            code=ADVANCES_EXCEED_JOB,
            capability=FEATURE,
            message=message,
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.CONDITION,
            blocks=False,
        )
    ]


def _table_notices(
    rules: PieceworkRules, terms: HourlyTerms, day: date
) -> list[CalculationIssue]:
    """Return the notice of the minimum profits kept for a role.

    Returns:
        A notice that does not block for each role with a share of its own at
        the level, when the roles of the worker are not stated.
    """
    if terms.roles is not None:
        return []
    tables = {
        role: rules.minimum_of(terms.level_code, frozenset({role}))
        for role in rules.minimum_by_role
    }
    return [
        CalculationIssue(
            code=OTHER_TABLE,
            capability=FEATURE,
            message=(
                f"the CCNL sets the minimum profit of the role {role!r} at "
                f"{series.value_at(day):.2%} of the minimo, and the amounts shown "
                "do not: state it in Employment.roles if it is the case, or an "
                "empty set if not"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.CONDITION,
            blocks=False,
        )
        for role, series in tables.items()
        if series is not None
    ]


def _handle_piecework(event: PieceworkEvent, ctx: _EventHandlerCtx) -> EventEffect:
    """Pay the profit of the hours and what it misses of the least one.

    Returns:
        One earning for the profit and one for the top-up, each when positive,
        with their postings, the INPS, IRPEF and TFR deltas and the
        ``piecework`` decision.
    """
    rules = piecework_rules(event, ctx.hourly)
    floor = piecework_floor(event, rules, ctx.hourly)
    profit = money(event.profit)
    top_up = max(_ZERO, floor.amount - profit)
    due = profit + top_up
    advanced = money(event.already_paid or _ZERO)
    paid_profit = max(_ZERO, profit - advanced)
    top_up = max(_ZERO, due - advanced) - paid_profit
    resolution = _require_resolution(ctx.resolver, _KIND, ctx.context)
    average = event.guarantee == "average"
    parts = (
        ("piecework", paid_profit, "piecework profit"),
        ("piecework_average", top_up, "average piecework profit")
        if average
        else ("piecework_minimum", top_up, "piecework profit up to the least due"),
    )
    topped_up = PIECEWORK_AVERAGE if average else PIECEWORK_TOPPED_UP
    items = [
        BonusEarning(
            item_id=f"{ctx.evt_id}_{suffix}",
            competence_period=ctx.cp,
            payment_date=ctx.payment_date,
            quantity=event.hours,
            amount=amount,
            kind=_KIND,
            source=source,
        )
        for suffix, amount, source in parts
        if amount
    ]
    inps, tfr, irpef = _treatment_deltas(
        _treatment_from_resolution(resolution), paid_profit + top_up
    )
    decision = CalculationDecision(
        capability=FEATURE,
        status=CalculationStatus.FINAL,
        reason_code=topped_up if top_up else PIECEWORK_PAID,
        rule=f"{ctx.hourly.ruleset}:work_rules.piecework",
        rule_version=ctx.hourly.version,
        amount=paid_profit + top_up,
        inputs={
            "hours": event.hours,
            "profit": profit,
            "hourly_minimum": floor.hourly_minimum,
            "minimum_share": "none" if floor.share is None else floor.share,
            "guarantee": event.guarantee or "none",
            "guaranteed_hourly": "none"
            if floor.guaranteed is None
            else floor.guaranteed,
            "least_profit": floor.amount,
            **({"already_paid": advanced} if event.already_paid is not None else {}),
        },
        source=rules.provenance.location,
    )
    return EventEffect(
        items=list(items),
        intents=[
            PostingIntent(
                entry_id=f"cash_{item.item_id}",
                source_item_id=item.item_id,
                pay_item_kind=_KIND,
                account=AccountKind.CASH_EARNINGS,
                amount=item.amount,
                policy_decision_id=resolution.policy_id,
            )
            for item in items
        ],
        inps_delta=inps,
        tfr_delta=tfr if piecework_in_tfr(ctx.hourly.ccnl) else _ZERO,
        irpef_delta=irpef,
        decisions=[decision],
        issues=[
            *_excess_notice(advanced, due),
            *_table_notices(rules, ctx.hourly, event.event_date),
        ],
    )
