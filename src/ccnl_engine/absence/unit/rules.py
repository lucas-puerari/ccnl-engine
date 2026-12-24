"""What an unpaid absence deducts, and of how many a monthly pay is made.

Days for a daily rule, hours for ``by_hourly`` and for an absence of less
than a day: at the hourly quota when the rule says so, over the hours of the
full-time schedule in the month under ``by_month_hours`` (Tessile SMI art. 45:
"retribuzione mensile / ore lavorative del mese").
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.models import DailyDivisorMethod
from ccnl_engine.compensation.proration.rules import month_working_days
from ccnl_engine.working_time.hourly.validators import Unstated

if TYPE_CHECKING:
    from ccnl_engine.absence.inputs import AbsenceEvent
    from ccnl_engine.absence.models import AbsenceRules
    from ccnl_engine.working_time.hourly.policies import HourlyTerms

__all__ = ["DAILY_DIVISORS", "absent_units"]

#: Days of one monthly pay of each daily method.
DAILY_DIVISORS = {
    DailyDivisorMethod.BY_22: Decimal(22),
    DailyDivisorMethod.BY_25: Decimal(25),
    DailyDivisorMethod.BY_26: Decimal(26),
    DailyDivisorMethod.BY_30: Decimal(30),
}


def _named(terms: HourlyTerms, method: DailyDivisorMethod) -> str:
    """Return how a refusal names the rule of the CCNL.

    Returns:
        The start of the sentence, up to what is missing.
    """
    return f"the CCNL ({terms.ruleset}) deducts an absence by {method.value} and"


def absent_units(
    event: AbsenceEvent, terms: HourlyTerms, rules: AbsenceRules
) -> tuple[Decimal, Decimal | None] | str | Unstated:
    """Return the units deducted and those of a monthly pay, or why not.

    Returns:
        The working days and the divisor of a daily rule, the hours of
        :func:`_hour_units`, or the reason the absence is not derived.
    """
    method = rules.daily_divisor_method
    if method is DailyDivisorMethod.BY_HOURLY:
        return event.hours, None
    if event.working_days is None:
        return _hour_units(event, terms, rules)
    if terms.part_time and terms.vertical:
        return (
            f"{_named(terms, method)} the day of a vertical part time is not such a "
            "quota"
        )
    if method is DailyDivisorMethod.BY_MONTH_HOURS:
        return Decimal(event.working_days), month_working_days(event.event_date)
    return Decimal(event.working_days), DAILY_DIVISORS[method]


def _hour_units(
    event: AbsenceEvent, terms: HourlyTerms, rules: AbsenceRules
) -> tuple[Decimal, Decimal | None] | Unstated:
    """Return the hours an absence of hours deducts under a daily rule.

    Returns:
        The hours, with the hours of the month for ``by_month_hours`` and
        ``None`` for the hourly quota, or the input left out.
    """
    named = _named(terms, rules.daily_divisor_method)
    if rules.daily_divisor_method is DailyDivisorMethod.BY_MONTH_HOURS:
        day = rules.hours_of_day(
            terms.full_time_weekly_hours, terms.full_time_week_days
        )
        if day is None:
            return Unstated(
                "Employment.full_time_weekly_hours",
                f"{named} the hours of a full-time week of five days are not known",
            )
        return event.hours, day * month_working_days(event.event_date)
    if rules.hours_at_hourly_quota:
        return event.hours, None
    field = "AbsenceEvent.working_days"
    return Unstated(field, f"{named} {field} is not stated")
