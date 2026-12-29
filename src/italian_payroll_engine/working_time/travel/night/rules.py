"""The night allowance of a trasferta (Logistica art. 16)."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import rule_scope
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
    from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance

__all__ = ["night_amount"]

_FEATURE = "travel_allowance"
_ZERO = Decimal(0)


def night_amount(
    event: TravelAllowanceEvent, rules: CcnlTravelAllowance, ruleset: str
) -> Decimal:
    """Return the CCNL night allowance of the days of the event.

    Logistica art. 16: "euro 0,93 per ciascuna indennità di trasferta da 18
    a 24 ore, oppure per ogni indennità di trasferta dovuta per l'assenza
    coincidente, anche in parte, con l'orario notturno".

    Returns:
        The amount for each day of at least ``night_from_hours`` away, or,
        when the CCNL pays it on the night hours, of a day with a trasferta
        allowance whose absence overlaps them; zero otherwise.

    Raises:
        MissingRuleError: When the CCNL pays it on the night hours and the
            event does not state whether the absence overlaps them.
    """
    night, hours = rules.night_allowance, event.hours_away
    if night is None or hours is None:
        return _ZERO
    due = hours >= rules.night_from_hours
    if not due and rules.night_on_overlap and rules.band_of(hours) is not None:
        if event.night_overlap is None:
            msg = "the CCNL pays the night allowance on the night: state night_overlap"
            raise MissingRuleError(msg, as_of=event.event_date, feature=_FEATURE)
        due = event.night_overlap
    if not due:
        return _ZERO
    with rule_scope(ruleset=ruleset, feature=_FEATURE):
        return money(night.value_at(event.event_date) * event.days)
