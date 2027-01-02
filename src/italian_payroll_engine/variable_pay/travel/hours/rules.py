"""The pay of the hours of travel of a trasferta."""

from __future__ import annotations

from decimal import ROUND_HALF_DOWN, Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import rule_scope
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import (
    InvalidInputError,
    MissingRequiredFactError,
    MissingRuleError,
)
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
    from italian_payroll_engine.variable_pay.travel.models import TravelTerms
    from italian_payroll_engine.working_time.travel.hours.models import TravelHoursTiers
    from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance

__all__ = [
    "TRAVEL_HOURS_UNSTATED",
    "hourly_service_daily",
    "travel_hours_pay",
    "travel_wage",
    "unstated_hours",
]

_ZERO = Decimal(0)
_FEATURE = "travel_allowance"
#: Notice of a trasferta whose hours of travel are not stated.
TRAVEL_HOURS_UNSTATED = "travel_hours_unstated"


def hourly_service_daily(
    event: TravelAllowanceEvent, rules: CcnlTravelAllowance, ruleset: str
) -> Decimal:
    """Return the allowance of each day of a service paid by the hour away.

    Mobilità Area AF art. 77.2.1: "si sommano le prestazioni mensili per
    ciascuna delle tipologie sopra indicate, arrotondando ad ora intera la
    frazione di ora superiore a 30 minuti".  A shorter fraction is not paid.

    Returns:
        The amount of the whole hours of the event over its days, not
        rounded: the days together give it back to the cent.

    Raises:
        InvalidInputError: When the CCNL pays no such service.
        MissingRequiredFactError: When the event does not state its hours.
        MissingRuleError: When the CCNL has no amount abroad.
    """
    service = rules.hourly_services.get(event.hourly_service or "")
    if service is None:
        named = ", ".join(rules.hourly_services) or "none"
        msg = f"the CCNL pays by the hour these services: {named}"
        raise InvalidInputError(
            msg, field="TravelAllowanceEvent.hourly_service", feature=_FEATURE
        )
    if event.mission_hours is None:
        msg = "the CCNL pays this service by the hour: its hours are not stated"
        raise MissingRequiredFactError(
            msg,
            feature=_FEATURE,
            remediation="State TravelAllowanceEvent.mission_hours.",
        )
    series = service.abroad if event.abroad else service.italy
    if series is None:
        msg = "the CCNL states no amount of this service abroad"
        raise MissingRuleError(msg, as_of=event.event_date, feature=_FEATURE)
    hours = event.mission_hours.to_integral_value(ROUND_HALF_DOWN)
    with rule_scope(ruleset=ruleset, feature=_FEATURE):
        return hours * series.value_at(event.event_date) / event.days


def travel_hours_pay(
    event: TravelAllowanceEvent, terms: TravelTerms | None, daily: Decimal
) -> Decimal:
    """Return the pay of the hours of travel outside the working hours of a day.

    Laterizi art. 89 lett. a: "un'indennità pari al 35% della retribuzione
    oraria normale calcolata ai sensi dell'art. 23 per le ore di viaggio
    effettivamente compiute oltre l'orario di lavoro contrattuale".

    Returns:
        ``travel_hours`` times ``travel_hours_share`` of the hourly base of
        the worker, the first span of a CCNL with two at all of it; zero
        when the event states its own amount, the CCNL pays no such share,
        the worker or the place has no allowance, or the ``daily`` amount of
        the day absorbs the hours.  Where the CCNL states an amount for each
        hour: that amount, not rounded, and zero for hours not stated.

    Raises:
        MissingRuleError: When the event does not state the hours and no
            amount of the day is due without them, or the run has no hourly
            base.
    """
    rules = _hours_rules(event, terms, daily)
    if terms is None or rules is None:
        return _ZERO
    if rules.travel_hours_share is None:
        return _hours_amount(event, rules, terms)
    if event.travel_hours is None and (daily > _ZERO or _quiet(rules, terms)):
        return _ZERO
    if event.travel_hours is None or terms.hourly is None:
        fact = "daily_amount" if event.travel_hours is not None else "travel_hours"
        msg = f"the CCNL pays the hours of travel: state TravelAllowanceEvent.{fact}"
        raise MissingRuleError(msg, as_of=event.event_date, feature=_FEATURE)
    share = rules.travel_hours_share
    base = terms.hourly.base(
        event.event_date,
        "TravelAllowanceEvent.daily_amount",
        _FEATURE,
        rules.travel_hours_base,
        excluded=rules.travel_hours_base_excluded,
    )
    paid_hours = event.travel_hours
    if rules.travel_hours_daily_cap is not None:
        paid_hours = min(paid_hours, rules.travel_hours_daily_cap)
    hours = paid_hours * share
    if rules.travel_hours_tiers is not None:
        hours += min(paid_hours, _whole_hours(event, rules.travel_hours_tiers)) * (
            1 - share
        )
    return money(hours * base.rate)


def _hours_amount(
    event: TravelAllowanceEvent, rules: CcnlTravelAllowance, terms: TravelTerms
) -> Decimal:
    """Return the pay of the hours of travel at the amount the CCNL states.

    Returns:
        The hours of the day times the amount, not rounded: the hours of a
        mission spread over its days give their pay back to the cent.
    """
    with rule_scope(ruleset=terms.ruleset, feature=_FEATURE):
        amount = present(rules.travel_hours_amount).value_at(event.event_date)
    return (event.travel_hours or _ZERO) * amount


def _pays_hours(rules: CcnlTravelAllowance, daily: Decimal) -> bool:
    """Return whether the CCNL pays the hours of travel of a day.

    Returns:
        ``True`` for a share of the pay, and for an amount on a day with an
        allowance: the amount increases it and is not due alone.
    """
    if rules.travel_hours_share is not None:
        return True
    return rules.travel_hours_amount is not None and daily > _ZERO


def _hours_rules(
    event: TravelAllowanceEvent, terms: TravelTerms | None, daily: Decimal
) -> CcnlTravelAllowance | None:
    """Return the CCNL allowance when it pays the worker the hours of travel.

    Returns:
        ``None`` when the event states its own amount, the CCNL pays
        nothing for the hours, the worker (the role left out included) or the
        place has none, or the ``daily`` amount absorbs the hours.
    """
    rules = None if terms is None else terms.resolved(event.event_date)
    if event.daily_amount is not None or terms is None or rules is None:
        return None
    tiers = rules.travel_hours_tiers
    held = terms.roles or ()
    left_out = tiers is not None and tiers.excluded_role in held
    if (
        not _pays_hours(rules, daily)
        or left_out
        or not terms.entitled(rules, event.event_date)
    ):
        return None
    if rules.travel_hours_absorbed and daily > _ZERO:
        return None
    if rules.outside_municipality_only and not event.outside_municipality:
        return None
    return rules


def _quiet(rules: CcnlTravelAllowance, terms: TravelTerms) -> bool:
    """Return whether the level or the category says the hours are not paid.

    Returns:
        ``True`` for a level surely of the excluded personnel, or a quadro
        where the CCNL excludes one.
    """
    tiers = rules.travel_hours_tiers
    if tiers is None or tiers.excluded_role is None:
        return False
    level = None if terms.hourly is None else terms.hourly.level_code
    return level in tiers.quiet_levels or terms.category is WorkerCategory.QUADRO


def unstated_hours(
    event: TravelAllowanceEvent, terms: TravelTerms | None, daily: Decimal
) -> list[CalculationIssue]:
    """Return the notice of the hours of travel the event does not state.

    Returns:
        A notice that does not block: the allowance is right, the pay of the
        hours may be missing.  None when the CCNL pays the worker no hours,
        for a quadro and for a level that is of the excluded personnel.
    """
    rules = _hours_rules(event, terms, daily)
    if terms is None or rules is None or event.travel_hours is not None:
        return []
    if _quiet(rules, terms):
        return []
    share = rules.travel_hours_share
    paid = (
        "an amount for each hour of"
        if share is None
        else f"{share:.0%} of the hour for"
    )
    message = (
        f"the CCNL also pays {paid} the travel outside the "
        "working hours: the pay of those hours may be missing. State "
        "TravelAllowanceEvent.travel_hours, 0 for none"
    )
    return [
        CalculationIssue(
            code=TRAVEL_HOURS_UNSTATED,
            capability=_FEATURE,
            message=message,
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.CONDITION,
            blocks=False,
        )
    ]


def _whole_hours(event: TravelAllowanceEvent, tiers: TravelHoursTiers) -> Decimal:
    """Return the hours of travel outside the working hours paid whole.

    The hours travelled within the working hours, already in the monthly pay,
    use the span first.

    Returns:
        The hours of the first span left, at most ``travel_hours``.

    Raises:
        MissingRuleError: When the event does not state the hours of travel
            within the working hours.
    """
    if not tiers.whole_hours:
        return _ZERO
    if event.travel_hours_at_work is None:
        msg = (
            "the CCNL pays whole the first hours of travel of the day: state "
            "TravelAllowanceEvent.travel_hours_at_work, 0 for none"
        )
        raise MissingRuleError(msg, as_of=event.event_date, feature=_FEATURE)
    left = max(_ZERO, tiers.whole_hours - event.travel_hours_at_work)
    return min(left, event.travel_hours or _ZERO)


def travel_wage(
    event: TravelAllowanceEvent, terms: TravelTerms | None, hours_pay: Decimal
) -> Decimal:
    """Return the pay of the travel hours of the event that is wage.

    Returns:
        ``hours_pay`` for each day when the CCNL pays the hours as wage
        (:class:`TravelHoursTiers`), else zero.
    """
    rules = None if terms is None else terms.resolved(event.event_date)
    if rules is None or rules.travel_hours_tiers is None:
        return _ZERO
    return money(hours_pay * event.days)
