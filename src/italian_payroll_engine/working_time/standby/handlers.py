"""Handler of the standby pay (indennità di reperibilità)."""

from __future__ import annotations

from dataclasses import dataclass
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
from italian_payroll_engine.pay_item.facade import StandbyEarning
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import _ZERO, _require_resolution
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.standby.inputs import StandbyKind
from italian_payroll_engine.working_time.standby.rules import (
    reject_manager,
    standby_issues,
    travel_pay,
)
from italian_payroll_engine.working_time.standby.share.rules import call_rate, share_pay

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.validity.rules import TimeSeries
    from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
    from italian_payroll_engine.working_time.standby.inputs import StandbyEvent
    from italian_payroll_engine.working_time.standby.models import (
        StandbyBand,
        StandbyRates,
        StandbyRules,
    )

__all__ = ["StandbyTerms", "_handle_standby"]

_FEATURE = "standby"
_KIND = "standby_earning"


@dataclass(frozen=True)
class StandbyTerms:
    """The CCNL standby rules a run pays standby with.

    Attributes:
        rules: Standby rules of the CCNL, ``None`` when it has none.
        level_code: Level of the worker, selecting the band.
        ruleset: Ruleset identifier of the CCNL.
        version: Ruleset version.
    """

    rules: StandbyRules | None
    level_code: str
    ruleset: str
    version: str


def _series(rates: StandbyRates, kind: StandbyKind) -> TimeSeries:
    if kind is StandbyKind.HOURS:
        return rates.worked_day
    series: TimeSeries = getattr(rates, kind.value)
    return series


def _turn_pay(
    event: StandbyEvent,
    rules: StandbyRules,
    ruleset: str,
    *,
    hours_share: Decimal = Decimal(1),
) -> tuple[Decimal, Decimal]:
    """Return the complete-turn hourly rate and the prorated turn payment.

    Returns:
        The hourly rate and the turn payment after any worked-day hours
        proration, rounded to cents.

    Raises:
        MissingRuleError: When the event does not describe a permitted turn.
    """
    duration = rules.turn_hours
    minimum = rules.minimum_turn_hours
    holiday = rules.holiday_turn_multiplier
    permitted = {StandbyKind.HOURS}
    if holiday is not None:
        permitted.add(StandbyKind.HOLIDAY_HOURS)
    if (
        event.kind not in permitted
        or event.calls
        or duration is None
        or minimum is None
        or not minimum <= event.quantity <= duration
    ):
        msg = "the CCNL turn rate requires a permitted turn duration without calls"
        raise MissingRuleError(
            msg,
            as_of=event.event_date,
            feature=_FEATURE,
            ruleset=ruleset,
            remediation=(
                "state a permitted on-call turn; report interventions separately"
            ),
        )
    turn_rate = present(rules.turn_rate)
    with rule_scope(ruleset=ruleset, feature=_FEATURE):
        complete_rate = turn_rate.value_at(event.event_date)
    if event.kind is StandbyKind.HOLIDAY_HOURS:
        complete_rate *= present(holiday)
    rate = complete_rate / duration
    since = rules.short_turn_premium_from
    short = event.quantity < duration and (since is None or event.event_date >= since)
    multiplier = 1 + rules.short_turn_premium if short else 1
    turn = max(rate * event.quantity * multiplier, rules.minimum_turn_pay or _ZERO)
    return rate, money(turn * hours_share)


def _flat_pay(
    event: StandbyEvent, rules: StandbyRules, ruleset: str
) -> tuple[Decimal, Decimal]:
    """Return the flat rate of a night or residential day or month and the pay.

    Returns:
        The rate of one unit and the rounded pay of the units.

    Raises:
        MissingRuleError: When the CCNL pays no flat amount for the kind or
            the event states calls.
    """
    series, what = {
        StandbyKind.NIGHT: (rules.night_rate, "a night of standby"),
        StandbyKind.RESIDENTIAL_DAY: (
            rules.residential_day_rate,
            "a day of residential standby",
        ),
        StandbyKind.RESIDENTIAL_MONTH: (
            rules.residential_month_rate,
            "a month of residential standby",
        ),
    }[event.kind]
    if series is None or event.calls:
        msg = f"the CCNL pays no flat amount for {what} with no calls"
        raise MissingRuleError(
            msg,
            as_of=event.event_date,
            feature=_FEATURE,
            ruleset=ruleset,
            remediation="report the work of a call as overtime with its own event",
        )
    with rule_scope(ruleset=ruleset, feature=_FEATURE):
        rate = series.value_at(event.event_date)
    return rate, money(rate * event.quantity)


_FLAT = frozenset({
    StandbyKind.NIGHT,
    StandbyKind.RESIDENTIAL_DAY,
    StandbyKind.RESIDENTIAL_MONTH,
})


def _provenance(event: StandbyEvent, rules: StandbyRules) -> RuleProvenance | None:
    if event.kind is StandbyKind.NIGHT:
        return rules.night_provenance
    if event.kind in _FLAT:
        return rules.residential_provenance
    return rules.provenance


def _rules_of(
    event: StandbyEvent, terms: StandbyTerms | None
) -> tuple[StandbyRules, StandbyBand | None]:
    """Return the standby rules of the run and the band of the level.

    Returns:
        The rules and the band, ``None`` when the CCNL pays by the turn or
        a share of the hour.

    Raises:
        MissingRuleError: When the CCNL has no standby rules or the level
            is in no band of a CCNL that does not pay by the turn.
    """
    rules = None if terms is None else terms.rules
    band = None if rules is None or terms is None else rules.band_of(terms.level_code)
    turn = rules is not None and (rules.turn_rate or rules.hour_shares) is not None
    if terms is None or rules is None or (band is None and not turn):
        detail = (
            "the CCNL of the run has no standby rates"
            if terms is None or rules is None
            else f"level {terms.level_code!r} is in no standby band of the CCNL"
        )
        raise MissingRuleError(
            detail,
            as_of=event.event_date,
            feature=_FEATURE,
            ruleset=None if terms is None else terms.ruleset,
            remediation="pay the standby as a bonus with the CCNL amount",
        )
    return rules, None if turn else band


def _band_pay(
    event: StandbyEvent, rules: StandbyRules, band: StandbyBand, ruleset: str
) -> tuple[Decimal, Decimal, Decimal]:
    """Return the rate, the pay and the call fee of a band of the level.

    Returns:
        The rate of the kind (per hour over the divisor), the standby pay
        and the fee of each call.

    Raises:
        MissingRuleError: When the event counts hours and the CCNL pays by
            the day only (no ``hourly_divisor``), or the hours of a holiday or a
            month, which only the CCNLs that pay a share of the pay set.
    """
    unpriced = {
        StandbyKind.HOLIDAY_HOURS: "an hour of standby on a holiday",
        StandbyKind.MONTH: "a month of standby",
    }.get(event.kind)
    if unpriced is not None:
        msg = f"the CCNL sets no pay for {unpriced}: state days"
        raise MissingRuleError(
            msg, as_of=event.event_date, feature=_FEATURE, ruleset=ruleset
        )
    call_fee = present(rules.call_fee)
    with rule_scope(ruleset=ruleset, feature=_FEATURE):
        rate = _series(band.rates, event.kind).value_at(event.event_date)
        fee = call_fee.value_at(event.event_date)
    if event.kind is StandbyKind.HOURS:
        if rules.hourly_divisor is None:
            msg = "the CCNL pays standby by the day only: state days, not hours"
            raise MissingRuleError(
                msg, as_of=event.event_date, feature=_FEATURE, ruleset=ruleset
            )
        rate /= rules.hourly_divisor
    return rate, money(rate * event.quantity), fee


def _handle_standby(event: StandbyEvent, ctx: _EventHandlerCtx) -> EventEffect:
    """Handle a standby period at the CCNL rates of the worker's level.

    Returns:
        Handler result with the standby item, its ledger entry, the base
        deltas and the ``standby`` decision.
    """
    terms = ctx.standby
    rules, band = _rules_of(event, terms)
    terms = present(terms)
    reject_manager(event, rules, ctx.hourly)
    if event.kind in _FLAT:
        rate, standby = _flat_pay(event, rules, terms.ruleset)
        fee = _ZERO
    elif rules.hour_shares is not None:
        rate, standby = share_pay(event, rules.hour_shares, ctx.hourly)
        fee = _ZERO
    elif band is None:
        rate, standby = _turn_pay(
            event, rules, terms.ruleset, hours_share=ctx.hourly.turn_hours_share
        )
        fee = _ZERO
    else:
        rate, standby, fee = _band_pay(event, rules, band, terms.ruleset)
        fee += call_rate(event, rules.call_shares, ctx.hourly)
    call_pay = money(fee * event.calls)
    provenance = _provenance(event, rules)
    travel = travel_pay(event, rules, ctx.hourly)
    gross = standby + call_pay + travel
    in_tfr = rules.tfr_applies(terms.level_code, ctx.hourly.roles)
    resolution = _require_resolution(ctx.resolver, _KIND, ctx.context)
    item = StandbyEarning(
        item_id=ctx.evt_id,
        competence_period=ctx.cp,
        payment_date=ctx.payment_date,
        quantity=event.quantity,
        amount=gross,
    )
    decision = CalculationDecision(
        capability=_FEATURE,
        status=CalculationStatus.FINAL,
        reason_code="ccnl_standby_rate_applied",
        rule=terms.ruleset,
        rule_version=terms.version,
        inputs={
            "level_code": terms.level_code,
            "kind": event.kind.value,
            "quantity": event.quantity,
            "rate": rate,
            "calls": str(event.calls),
            "call_fee": fee,
            "travel_pay": travel,
            "in_tfr_base": str(in_tfr).lower(),
        },
        source=None if provenance is None else provenance.location,
        amount=gross,
    )
    return EventEffect(
        items=[item],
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
        tfr_delta=gross if in_tfr else _ZERO,
        decisions=[decision],
        issues=standby_issues(event, rules, ctx.hourly),
    )
