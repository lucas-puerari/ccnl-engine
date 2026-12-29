"""Handler of the electoral duty on rest days and holidays: pay or rest.

L. 69/1992 art. 1 (Normattiva, page sha256 f2aa6216671136ca...,
https://www.normattiva.it/uri-res/N2Ls?urn:nir:stato:legge:1992-01-29;69~art1)
reads art. 119 c. 2 D.P.R. 361/1957, as replaced by art. 11 L. 53/1990 (page
sha256 54943e2a66b8593d..., same site, ``1990-03-21;53~art11``): the workers
"hanno diritto al pagamento di specifiche quote retributive, in aggiunta
alla ordinaria retribuzione mensile, ovvero a riposi compensativi, per i
giorni festivi o non lavorativi eventualmente compresi nel periodo di
svolgimento delle operazioni elettorali".

Each day is paid one daily quota of the monthly pay.  It is pay owed by the
employer for the employment (art. 51 c. 1 TUIR, art. 12 L. 153/1969) and no
exclusion of either names it, so it enters the IRPEF and INPS bases; it is
not the fee of the polling station, which the municipality pays.  It enters
the TFR base as the quota of a holiday on a Sunday does: the law counts the
day as one of work and sets its pay, no occasional sum (art. 2120 c. 2 c.c.).
It is no holiday work: no supplement is due and no work-time regime applies.
A holiday on a Sunday keeps its own quota (L. 260/1949 art. 5), owed whether
or not the worker serves.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.polling_duty.inputs import FEATURE
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.handlers import (
    EventEffect,
    _EventHandlerCtx,
    _treatment_deltas,
)
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.models import OneOffEarning
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import (
    _require_resolution,
    _treatment_from_resolution,
)

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.polling_duty.inputs import PollingDutyEvent

__all__ = [
    "DUTY_PAID",
    "DUTY_RESTED",
    "REST_UNSTATED",
    "_handle_polling_duty",
]

#: Reason of the decision on days of duty paid on top of the month.
DUTY_PAID = "polling_duty_paid"
#: Reason of the decision on days of duty given back as rest.
DUTY_RESTED = "polling_duty_compensatory_rest"
#: Blocker of days of duty neither stated as paid nor as rested.
REST_UNSTATED = "polling_duty_rest_unstated"
_KIND = "one_off_earning"
_RULE = "law/polling-duty:l69-1992-art1"
_ZERO = Decimal(0)


def _decision(
    ctx: _EventHandlerCtx,
    reason: str,
    amount: Decimal,
    inputs: dict[str, Decimal | str],
) -> CalculationDecision:
    return CalculationDecision(
        capability=FEATURE,
        status=CalculationStatus.FINAL,
        reason_code=reason,
        rule=_RULE,
        rule_version=str(ctx.tax_year),
        amount=amount,
        inputs=inputs,
    )


def _handle_polling_duty(event: PollingDutyEvent, ctx: _EventHandlerCtx) -> EventEffect:
    """Pay the days of duty, or record the rest taken instead.

    Returns:
        The blocker of an unstated choice; a nil decision for the days
        rested; else one earning of a daily quota per day, its posting and
        its INPS, IRPEF and TFR deltas.

    Raises:
        MissingRuleError: When the days are paid and the worker has no
            daily quota to pay them with.
    """
    dates = ",".join(day.isoformat() for day in event.days)
    if event.compensatory_rest is None:
        issue = CalculationIssue(
            code=REST_UNSTATED,
            capability=FEATURE,
            message=(
                f"whether the electoral duty of {dates} is paid or given back as "
                "rest is not stated (PollingDutyEvent.compensatory_rest): "
                "nothing is paid"
            ),
            status=CalculationStatus.INCOMPLETE,
            fact="compensatory_rest",
        )
        return EventEffect(issues=[issue])
    if event.compensatory_rest:
        return EventEffect(
            decisions=[_decision(ctx, DUTY_RESTED, _ZERO, {"days": dates})]
        )
    terms = ctx.polling_duty
    if terms is None or terms.divisor is None:
        msg = (
            f"the CCNL ({ctx.hourly.ruleset}) has no daily quota "
            "of a monthly pay for this worker, which a PollingDutyEvent is paid with"
        )
        raise MissingRuleError(
            msg,
            as_of=event.event_date,
            feature=FEATURE,
            remediation=(
                "Pay the days as a BonusEvent, or state "
                "PollingDutyEvent.compensatory_rest when they are rested."
            ),
        )
    count = Decimal(len(event.days))
    amount = money(count * terms.monthly / terms.divisor)
    resolution = _require_resolution(ctx.resolver, _KIND, ctx.context)
    inps, tfr, irpef = _treatment_deltas(_treatment_from_resolution(resolution), amount)
    item_id = f"{ctx.evt_id}_polling_duty"
    item = OneOffEarning(
        item_id=item_id,
        competence_period=ctx.cp,
        payment_date=ctx.payment_date,
        quantity=count,
        amount=amount,
        source=f"electoral duty on rest days or holidays: {dates} (L. 69/1992 art. 1)",
    )
    intent = PostingIntent(
        entry_id=f"cash_{item_id}",
        source_item_id=item_id,
        pay_item_kind=_KIND,
        account=AccountKind.CASH_EARNINGS,
        amount=amount,
        policy_decision_id=resolution.policy_id,
    )
    inputs: dict[str, Decimal | str] = {
        "days": dates,
        "monthly": terms.monthly,
        "divisor": terms.divisor,
    }
    return EventEffect(
        items=[item],
        intents=[intent],
        inps_delta=inps,
        tfr_delta=tfr,
        irpef_delta=irpef,
        decisions=[_decision(ctx, DUTY_PAID, amount, inputs)],
    )
