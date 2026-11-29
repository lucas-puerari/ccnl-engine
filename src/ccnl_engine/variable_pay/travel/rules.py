"""The pay of the hours of travel of a trasferta."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.errors import MissingRuleError
from ccnl_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from ccnl_engine.variable_pay.travel.inputs import TravelAllowanceEvent
    from ccnl_engine.variable_pay.travel.terms import TravelTerms

__all__ = ["travel_hours_pay"]

_ZERO = Decimal(0)
_FEATURE = "travel_allowance"


def travel_hours_pay(event: TravelAllowanceEvent, terms: TravelTerms | None) -> Decimal:
    """Return the pay of the hours of travel outside the working hours of a day.

    Laterizi art. 89 lett. a: "un'indennità pari al 35% della retribuzione
    oraria normale calcolata ai sensi dell'art. 23 per le ore di viaggio
    effettivamente compiute oltre l'orario di lavoro contrattuale".

    Returns:
        ``travel_hours`` times ``travel_hours_share`` of the hourly base of
        the worker; zero when the event states its own amount, the CCNL
        pays no such share, or the worker or the place has no allowance.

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
    if rules.outside_municipality_only and not event.outside_municipality:
        return _ZERO
    if event.travel_hours is None or terms.hourly is None:
        msg = (
            "the CCNL pays the hours of travel: state TravelAllowanceEvent.travel_hours"
        )
        raise MissingRuleError(msg, as_of=event.event_date, feature=_FEATURE)
    base = terms.hourly.base(
        event.event_date, "TravelAllowanceEvent.daily_amount", _FEATURE
    )
    return money(event.travel_hours * share * base.rate)
