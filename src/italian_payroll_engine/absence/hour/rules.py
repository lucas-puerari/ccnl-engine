"""The daily quotas the hours of an absence are held to.

An hour at the hourly quota and a day at the daily one do not agree: Turismo
divides the month by 172 hours and by 26 days, so the seventh hour of a day off
would cost more than the day (arts. 150 and 151).  No clause caps the hours at the
day: that the hours of one date stop at its daily quota, those of several absences
together, is the reading of the engine, the one more favourable to the worker.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Collection, Iterable
    from datetime import date

    from italian_payroll_engine.absence.inputs import AbsenceEvent
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

__all__ = [
    "beyond_its_dates",
    "days_deducted",
    "mean_share",
    "over_an_even_day",
    "share_on",
]

_WEEK = 7
_WEEK_DAYS = 5
#: Most hours of absence one date can stand for: past them the dates stated
#: are not those of the hours.  A bound of the engine, above any shift.
_DAY_HOURS = 12
#: Takes off the sum of the dates what their divisions leave past the cent.
_EXACT = Decimal("1E-12")


def beyond_its_dates(event: AbsenceEvent) -> bool:
    """Return whether an absence states more hours than its dates can hold.

    Returns:
        True above 12 hours for each date (168 hours stated on one day): they do
        not tell which days were missed, and no day limits them.
    """
    return event.hours > _DAY_HOURS * len(event.days)


def share_on(day: date, terms: HourlyTerms) -> Decimal:
    """Return the share of the full-time hours in force on ``day``.

    Returns:
        ``terms.day_share``, or in a month whose weekly hours change the share
        of the last change up to the day.
    """
    changes = reversed(terms.hours_changes)
    return next((share for start, share in changes if start <= day), terms.day_share)


def mean_share(event: AbsenceEvent, terms: HourlyTerms) -> Decimal:
    """Return the share of the full-time hours the dates of an absence have.

    Returns:
        The mean of :func:`share_on` over its dates.
    """
    shares = (share_on(day, terms) for day in event.days)
    return sum(shares, Decimal(0)) / len(event.days)


def over_an_even_day(event: AbsenceEvent, terms: HourlyTerms, share: Decimal) -> bool:
    """Return whether a part-timer of no stated pattern is absent for longer.

    Args:
        event: An unpaid absence of hours.
        terms: The hourly terms of the run.
        share: The share of the full-time hours on its dates.

    Returns:
        True for more hours on each date than his week has on each of the days
        of the full-time one: his part time cannot be horizontal.
    """
    full = terms.full_time_weekly_hours
    if terms.pattern is not None or full is None:
        return False
    even = full * share / (terms.full_time_week_days or _WEEK_DAYS)
    return event.hours / len(event.days) > even


def _dates(event: AbsenceEvent, held: Collection[date]) -> list[date]:
    """Return the dates the hours of ``event`` can be of.

    Returns:
        Its days but those another absence holds whole.
    """
    return [day for day in event.days if day not in held]


def days_deducted(
    event: AbsenceEvent,
    absences: Iterable[AbsenceEvent],
    day_hours: Decimal,
    rests: int,
    terms: HourlyTerms,
) -> Decimal | None:
    """Return the daily quotas the hours of an absence are held to.

    The hours of a range are spread over its dates, evenly or by the weekly hours
    in force on each, less the rest days of each whole week in it: Monday to
    Sunday is six quotas of a CCNL at 1/26.

    Args:
        event: An unpaid absence of hours.
        absences: The unpaid absences of the run without the caller's rate,
            ``event`` among them.
        day_hours: Hours that deduct one daily quota, the mean of its dates.
        rests: Days of a week the daily divisor does not count.
        terms: The hourly terms of the run, with the changes of its hours.

    Returns:
        The quotas, one at most for each date and shared with the hours of the
        other absences on it, none on a date an absence stated in
        ``working_days`` holds; ``None`` when no date is full and each hour
        deducts its own quota.
    """
    others = tuple(absences)
    held = {day for e in others if e.working_days is not None for day in e.days}
    of_hours = [(e, _dates(e, held)) for e in others if e.working_days is None]
    dates = _dates(event, held)
    if not dates:
        return Decimal(0)
    count = len(dates)
    most = Decimal(count - rests * (count // _WEEK)) / count
    shares = {day: share_on(day, terms) for e, _ in of_hours for day in e.days}
    # What each absence takes of a date at the full-time hours.
    taken = [(e.hours / sum(shares[day] for day in d), d) for e, d in of_hours if d]
    full = day_hours / mean_share(event, terms)
    loads = {
        day: sum((hours for hours, d in taken if day in d), Decimal(0)) / full
        for day in dates
    }
    if max(loads.values()) <= most:
        return None
    own = event.hours / sum(shares[day] for day in dates) / day_hours
    paid = {day: min(Decimal(1), most / load) for day, load in loads.items()}
    days = sum((own * shares[day] * part for day, part in paid.items()), Decimal(0))
    exact = days.quantize(_EXACT, rounding=ROUND_HALF_UP)
    whole = exact.to_integral_value()
    return whole if exact == whole else exact
