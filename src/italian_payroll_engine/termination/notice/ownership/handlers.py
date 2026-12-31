"""Handler of a resignation after the firm changed owner.

A worker the CCNL gives the right to leaves without the notice and owes none;
the employer pays a part of the indemnity of a dismissal
(:class:`~.models.OwnershipChange`).

READINGS.  The days run to the act of the resignation.  The part is of the
whole notice of a dismissal, with the ratei of the extra months, also when some
days were worked; a notice worked in full owes nothing, as the clause wants the
end "senza effettuazione del preavviso".

The sum is paid once on the end of the employment: taxed apart at the rate of
the TFR (art. 17 c. 1 lett. a and art. 19 c. 2 TUIR), out of the INPS base (art.
12 c. 4 lett. b L. 153/1969 leaves out the sums "la cui erogazione trae origine
dalla predetta cessazione", the indemnity "sostitutiva del preavviso" alone
excepted: this one is owed to who gives no notice, and is "aggiuntivo al
T.F.R.") and out of the TFR base.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import _require_resolution
from italian_payroll_engine.pay_item.severance.models import OwnershipChangeItem
from italian_payroll_engine.termination.notice.band.services import NOTICE, _unstated
from italian_payroll_engine.termination.notice.service.rules import service_band
from italian_payroll_engine.termination.notice.workdays.rules import (
    period_months,
    period_of,
)

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
    from italian_payroll_engine.termination.notice.ownership.models import (
        OwnershipChange,
    )
    from italian_payroll_engine.termination.notice.rules import NoticePeriod
    from italian_payroll_engine.termination.notice.services import NoticeTerms

__all__ = ["KIND", "ownership_change_effect"]

#: Pay item of the sum.
KIND = "ownership_change_indemnity_item"


def _clause(
    event: NoticeIndemnityEvent, terms: NoticeTerms, cause: TerminationCause
) -> OwnershipChange | None:
    """Return the clause the resignation falls under.

    Returns:
        ``None`` without a clause or a stated change, for another cause or
        category, for a just cause, whose whole indemnity is owed, and past
        the days of the clause.
    """
    rule = None if terms.rules is None else terms.rules.ownership_change
    changed = event.ownership_changed_on
    if rule is None or changed is None or terms.category is not rule.category:
        return None
    if cause is not TerminationCause.RESIGNATION or terms.just_cause:
        return None
    days = (event.received_on - changed).days
    return rule if days <= rule.within_days else None


def _dismissal_notice(
    event: NoticeIndemnityEvent, terms: NoticeTerms
) -> NoticePeriod | None:
    """Return the notice of a dismissal received the same day.

    Returns:
        The period, ``None`` without a band of the level or the service.
    """
    band, _ = service_band(terms, TerminationCause.DISMISSAL, event.received_on)
    if band is None or terms.rules is None:
        return None
    starts = terms.rules.start_of(band, event.received_on)
    return period_of(band, event.received_on, starts, terms.week_days, terms.holidays)


def ownership_change_effect(
    event: NoticeIndemnityEvent,
    terms: NoticeTerms,
    ended: date,
    cause: TerminationCause,
    ctx: _EventHandlerCtx,
) -> EventEffect | None:
    """Pay the worker who leaves without notice after a change of ownership.

    Returns:
        The item, its entry and its decision; the issue of the fact the band
        of the notice misses; ``None`` when the clause does not hold and the
        resignation follows the ordinary rules.
    """
    rule = _clause(event, terms, cause)
    if rule is None:
        return None
    missing = _unstated(terms, TerminationCause.DISMISSAL)
    if missing is not None:
        return missing
    period = _dismissal_notice(event, terms)
    if period is None or not period.unworked_days(ended):
        return None
    pays = period_months(period, terms.week_days)
    monthly = terms.monthly_with_ratei
    amount = money(monthly * pays / rule.divisor)
    resolution = _require_resolution(ctx.resolver, KIND, ctx.context)
    item = OwnershipChangeItem(
        item_id=ctx.evt_id,
        competence_period=ctx.cp,
        payment_date=ctx.payment_date,
        quantity=Decimal(1),
        amount=amount,
    )
    intent = PostingIntent(
        entry_id=f"ownership_change_{ctx.evt_id}",
        source_item_id=ctx.evt_id,
        pay_item_kind=KIND,
        account=AccountKind.CASH_EARNINGS,
        amount=amount,
        policy_decision_id=resolution.policy_id,
    )
    decision = CalculationDecision(
        capability=NOTICE,
        status=CalculationStatus.FINAL,
        reason_code="ownership_change_indemnity_due",
        rule=f"{terms.rule}.ownership_change",
        rule_version=terms.rule_version,
        inputs={
            "received_on": event.received_on.isoformat(),
            "ended_on": ended.isoformat(),
            "ownership_changed_on": str(event.ownership_changed_on),
            "indemnity_months": pays,
            "monthly_pay": monthly,
            "divisor": rule.divisor,
        },
        source=rule.provenance.location,
        amount=amount,
    )
    return EventEffect(items=[item], intents=[intent], decisions=[decision])
