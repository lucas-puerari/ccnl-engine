"""Pay of the work asked for in a night of presence."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import rule_scope
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
from italian_payroll_engine.ledger.models import AccountKind, PostingIntent
from italian_payroll_engine.pay_item.facade import PresenceWorkEarning
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import _require_resolution
from italian_payroll_engine.working_time.presence.inputs import FEATURE

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.working_time.presence.inputs import PresenceWorkEvent
    from italian_payroll_engine.working_time.presence.models import PresenceWork

__all__ = ["PRESENCE_WORK", "PresenceTerms", "_handle_presence_work"]

#: Reason of the decision of the hours paid.
PRESENCE_WORK = "presence_work_paid"
#: Notice on the premium of the hours between 22 and 6.
NIGHT_PREMIUM = "presence_work_night_premium"
_KIND = "presence_work_earning"


@dataclass(frozen=True)
class PresenceTerms:
    """The CCNL rule a run pays the work in a presence with.

    Attributes:
        rule: The CCNL rule, ``None`` when the CCNL has none.
        level_code: Level of the worker.
        ruleset: Ruleset identifier of the CCNL.
        version: Ruleset version.
    """

    rule: PresenceWork | None
    level_code: str
    ruleset: str
    version: str


def _hourly_rate(event: PresenceWorkEvent, rule: PresenceWork, ruleset: str) -> Decimal:
    """Return the hourly pay of the level of the work done.

    A day outside the table of the CCNL raises
    :class:`~italian_payroll_engine.errors.MissingRuleError`.

    Returns:
        The rate in force on the day.

    Raises:
        InvalidInputError: When the CCNL has no hourly pay for the level.
    """
    series = rule.hourly_rates.get(event.level_code)
    if series is None:
        msg = (
            f"level {event.level_code} has no hourly pay for the work in a "
            f"presence; the CCNL has {', '.join(rule.hourly_rates)}"
        )
        raise InvalidInputError(
            msg, field="PresenceWorkEvent.level_code", feature=FEATURE
        )
    with rule_scope(ruleset=ruleset, feature=FEATURE):
        return series.value_at(event.event_date)


def _night_notice(paid: Decimal, without: Decimal) -> CalculationIssue:
    """Return the notice of the reading that pays the night premium.

    Returns:
        A notice with both amounts, which does not block the run.
    """
    return CalculationIssue(
        code=NIGHT_PREMIUM,
        capability=FEATURE,
        message=(
            f"the work in the presence is paid {paid} EUR, with the premium of the "
            f"hours between 22 and 6; {without} EUR without it. The CCNL grants "
            "'le eventuali maggiorazioni contrattuali' without naming them"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        blocks=False,
    )


def _handle_presence_work(
    event: PresenceWorkEvent, ctx: _EventHandlerCtx
) -> EventEffect:
    """Pay the hours worked in a presence, on top of the pay of the month.

    Returns:
        The hours at the pay of the level of the work, with one premium: that
        of the weekly rest or holiday, or that of the hours between 22 and 6.
        In the TFR base: art. 41 c. 1 takes "l'ammontare delle retribuzioni
        percepite nell'anno".

    Raises:
        MissingRuleError: When the CCNL has no rule for such work.
        InvalidInputError: When the worker is not paid for a presence.
    """
    terms = ctx.presence
    if terms is None or terms.rule is None:
        msg = "the CCNL of the run pays no work in a night of presence"
        raise MissingRuleError(
            msg,
            as_of=event.event_date,
            feature=FEATURE,
            ruleset=None if terms is None else terms.ruleset,
            remediation="state the hours as an OvertimeEvent",
        )
    rule = terms.rule
    if terms.level_code not in rule.presence_levels:
        msg = (
            f"level {terms.level_code} is not paid for a presence: a "
            f"PresenceWorkEvent is of level {', '.join(rule.presence_levels)}"
        )
        raise InvalidInputError(msg, field="PresenceWorkEvent", feature=FEATURE)
    rate = _hourly_rate(event, rule, terms.ruleset)
    plain = rate * event.hours
    if event.rest_day_or_holiday:
        share, premium_hours = rule.rest_day_or_holiday_rate, event.hours
    else:
        share, premium_hours = rule.night_rate, event.night_hours
    gross = money(plain + rate * premium_hours * share)
    resolution = _require_resolution(ctx.resolver, _KIND, ctx.context)
    decision = CalculationDecision(
        capability=FEATURE,
        status=CalculationStatus.FINAL,
        reason_code=PRESENCE_WORK,
        rule=terms.ruleset,
        rule_version=terms.version,
        inputs={
            "level": event.level_code,
            "hourly_rate": rate,
            "hours": event.hours,
            "premium_rate": share,
            "premium_hours": premium_hours,
        },
        source=rule.provenance.location,
        amount=gross,
    )
    noticed = event.night_hours and not event.rest_day_or_holiday
    return EventEffect(
        items=[
            PresenceWorkEarning(
                item_id=ctx.evt_id,
                competence_period=ctx.cp,
                payment_date=ctx.payment_date,
                quantity=event.hours,
                amount=gross,
            )
        ],
        intents=[
            PostingIntent(
                entry_id=f"cash_{ctx.evt_id}",
                source_item_id=ctx.evt_id,
                pay_item_kind=_KIND,
                account=AccountKind.CASH_EARNINGS,
                amount=gross,
                policy_decision_id=resolution.policy_id,
            )
        ],
        inps_delta=gross,
        irpef_delta=gross,
        tfr_delta=gross,
        decisions=[decision],
        issues=[_night_notice(gross, money(plain))] if noticed else [],
    )
