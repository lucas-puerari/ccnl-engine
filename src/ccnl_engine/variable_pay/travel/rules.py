"""The pay of the hours of travel of a trasferta."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.errors import MissingRuleError
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.variable_pay.travel.agreed.rules import agreed_clause

if TYPE_CHECKING:
    from ccnl_engine.variable_pay.travel.inputs import TravelAllowanceEvent
    from ccnl_engine.variable_pay.travel.terms import TravelTerms
    from ccnl_engine.working_time.travel.hours.models import TravelHoursTiers
    from ccnl_engine.working_time.travel.models import CcnlTravelAllowance

__all__ = ["capped", "divided_band", "tfr_part", "travel_hours_pay", "travel_wage"]

_ZERO = Decimal(0)
_FEATURE = "travel_allowance"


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
        the day absorbs the hours.

    Raises:
        MissingRuleError: When the CCNL pays the hours and the event does not
            state them, or the run has no hourly base.
    """
    rules = None if terms is None else terms.resolved(event.event_date)
    if event.daily_amount is not None or terms is None or rules is None:
        return _ZERO
    share = rules.travel_hours_share
    if share is None or not terms.entitled(rules, event.event_date):
        return _ZERO
    if rules.travel_hours_absorbed and daily > _ZERO:
        return _ZERO
    if rules.outside_municipality_only and not event.outside_municipality:
        return _ZERO
    if event.travel_hours is None or terms.hourly is None:
        msg = (
            "the CCNL pays the hours of travel: state TravelAllowanceEvent.travel_hours"
        )
        raise MissingRuleError(msg, as_of=event.event_date, feature=_FEATURE)
    base = terms.hourly.base(
        event.event_date,
        "TravelAllowanceEvent.daily_amount",
        _FEATURE,
        rules.travel_hours_base,
    )
    hours = event.travel_hours * share
    if rules.travel_hours_tiers is not None:
        hours += _whole_hours(event, rules.travel_hours_tiers) * (1 - share)
    return money(hours * base.rate)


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


def divided_band(
    event: TravelAllowanceEvent,
    rules: CcnlTravelAllowance,
    share: Decimal,
    monthly: Decimal,
) -> Decimal:
    """Return a band stated as a share of the daily pay.

    Autoferrotranvieri art. 20 c. 11: the diaria (50% or 15%) and the
    pernottazione (40%) "sulla quota giornaliera della retribuzione
    normale", the pernottazione due with a diaria and a night away (c. 4).

    Returns:
        ``share``, plus ``overnight_share`` on a day of a positive share
        with an overnight stay away, times ``monthly`` over the divisor.

    Raises:
        MissingRuleError: When the CCNL pays the overnight stay and the
            event does not say whether the day has one.
    """
    overnight = rules.overnight_share
    if overnight is not None and share > _ZERO:
        if event.overnight is None:
            msg = (
                "the CCNL pays the overnight stay away: state "
                "TravelAllowanceEvent.overnight"
            )
            raise MissingRuleError(msg, as_of=event.event_date, feature=_FEATURE)
        share += overnight if event.overnight else _ZERO
    return money(share * monthly / (rules.bands_divisor or Decimal(1)))


def capped(
    event: TravelAllowanceEvent, terms: TravelTerms | None, daily: Decimal
) -> tuple[TravelAllowanceEvent, Decimal]:
    """Return the days of ``event`` the CCNL pays in the month, and their amount.

    Comunicazione artigianato art. 53: "per un massimo di 10 giornate
    lavorative al mese".  The trasferta events of the run before ``event``
    in the same month use the days first (the event itself, else an equal
    one, else none); the cap is per run, a later run of the month does not
    see the days of the earlier one.

    Returns:
        ``event`` and ``daily`` unchanged without a cap, a stated amount or
        days left over; else the event of the days left and ``daily``, or
        ``event`` and zero when none is left.
    """
    rules = None if terms is None else terms.resolved(event.event_date)
    cap = None if rules is None else rules.max_days_per_month
    if cap is None or terms is None or event.daily_amount is not None:
        return event, daily
    events = terms.events
    index = next(
        (i for i, e in enumerate(events) if e is event),
        events.index(event) if event in events else 0,
    )
    month = (event.event_date.year, event.event_date.month)
    used = sum(
        e.days
        for e in terms.events[:index]
        if (e.event_date.year, e.event_date.month) == month
    )
    left = max(0, cap - used)
    if left >= event.days:
        return event, daily
    return (replace(event, days=left), daily) if left else (event, _ZERO)


def tfr_part(
    event: TravelAllowanceEvent,
    terms: TravelTerms | None,
    gross: Decimal,
    taxable: Decimal,
) -> tuple[str, Decimal]:
    """Return what of the allowance enters the TFR base, and its amount.

    Returns:
        The event's choice; else, of an agreed diaria, the larger of its pay
        share and the taxable part; else the CCNL's.  The event is rejected
        when neither states it.
    """
    clause = agreed_clause(event, terms)
    if event.tfr_base is None and clause is not None and not event.relocation:
        share = money(gross * clause.pay_share)
        if share > taxable:
            return "agreed_share", share
        return "above_exempt", taxable
    base = event.tfr_base or _ccnl_tfr_base(event, terms)
    return base, {"none": _ZERO, "whole": gross, "above_exempt": taxable}[base]


def _ccnl_tfr_base(event: TravelAllowanceEvent, terms: TravelTerms | None) -> str:
    rules = None if terms is None else terms.resolved(event.event_date)
    if rules is None or rules.tfr_base is None:
        msg = (
            "the CCNL states no TFR rule for the allowance (art. 2120 c.c. "
            "leaves it to the CCNL)"
        )
        raise MissingRuleError(
            msg,
            as_of=event.event_date,
            feature=_FEATURE,
            remediation="Pass TravelAllowanceEvent.tfr_base.",
        )
    return rules.tfr_base
