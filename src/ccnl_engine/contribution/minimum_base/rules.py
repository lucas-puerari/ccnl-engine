"""Minimum INPS base of a run: the CCNL pay and the daily minimale.

The base contributions are computed on is never below two floors (INPS
circ. 6/2026 par. 1):

- the pay of the collective agreement (D.L. 338/1989 art. 1 c. 1), read in
  the comparatively most representative CCNL of the category (L. 549/1995
  art. 2 c. 25).  The engine computes the pay of the CCNL of the request
  from its tables, so this floor is the pay chain itself; whether that CCNL
  is the most representative one of the category is not a fact the engine
  holds;
- the minimum daily pay of D.L. 463/1983 art. 7 c. 1, counted on the 26
  days of a fully paid month (full time), or for part time on the hourly
  minimum of D.Lgs. 81/2015 art. 11 c. 1 times the contracted hours of the
  month (the weekly hours over a month of 26 days of a six-day week).

Art. 7 c. 5 excludes apprentices; it keeps the operai agricoli from the
adjustment to 9.50%, so their minimum is the 51.70 of Tabella A (INPS circ.
6/2026, allegato 1, note 2), while their part time takes the hourly minimum
of 58.13 x 6/39 (circ. 43/2026 par. 5).  Declared by the days worked, an
operaio agricolo paid by the hour has the daily minimum times the days of
presence.  Domestic work has its own hourly
contributions and no ordinary INPS rules.  A month a vertical
part time does not work pays no hour, so it has no minimum; nor does a
month whose employed days are all a maternity leave or a work-injury
inability after the injury day, credited with figurative contributions
(D.Lgs. 151/2001 art. 25; the injury day is paid by the employer).  The pay compared is
the INPS base of the run that posts the monthly pay of a fully employed
month.  The day count of a partial month, of a month with an absence or
sick leave (whose reduced pay circ. 6/2026 par. 1 and the Uniemens element
``<RispettoMinimale>`` exempt), of a sector without a sourced monthly day
count, and whether the pay an adjustment adds to the month or the
extra-month ratei settled at termination count toward the minimum, are not
sourced: when the base is below the highest minimum the month can have, the
minimum is undetermined instead of guessed, and the run is not payable.

An extra month paid by a run of its own is contributed on its pay.  No
source says for every employee whether it counts toward the minimum of the
month it is paid in, as INPS circ. 196/1995 says for the Fondo Volo; the
base of that run is its pay in both readings, so it has no minimum here.
The reading moves only the raise of the ordinary run of the month
(limitation ``inps_minimum_extra_month``).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from typing import TYPE_CHECKING

from ccnl_engine.contribution.minimum_base.models import MonthPosition
from ccnl_engine.contribution.minimum_base.results import MinimumBase, MinimumBaseReason
from ccnl_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

    from ccnl_engine.contribution.minimum_base.models import MinimumBaseRule

__all__ = ["resolve_minimum_base"]

_DAY = timedelta(days=1)
#: Days of the week INPS counts the daily minimum on, Monday to Saturday.
_SIX_DAY_WEEK = 6
#: Most days of a six-day week a calendar month holds (31 days from Monday).
_MOST_MONTH_DAYS = 27


def _working_days(span: tuple[date, date]) -> int:
    """Return the days of a six-day week, Monday to Saturday, in ``span``.

    Returns:
        The days of the span, both ends included, other than Sundays.
    """
    first, last = span
    days = (first + _DAY * n for n in range((last - first).days + 1))
    return sum(1 for day in days if day.weekday() < _SIX_DAY_WEEK)


def _bound_days(rule: MinimumBaseRule, span: tuple[date, date] | None) -> int:
    """Return the most days the minimum of the month can be counted on.

    A fully paid month counts the sourced monthly days.  Without them the
    count is not known, even on a shorter normal week: INPS counts the days
    of a six-day week also when the hours are spread on five, so the bound
    is the most days of a six-day week a calendar month holds (27).  A
    partly employed month counts no more than the days of a six-day week in
    its employed span.

    Returns:
        The days the highest minimum of the month is counted on.
    """
    most = rule.monthly_days or _MOST_MONTH_DAYS
    return most if span is None else min(most, _working_days(span))


def _bound(rule: MinimumBaseRule, position: MonthPosition) -> Decimal:
    """Return the highest minimum the month of the run can have.

    Full time: the daily minimum times the most days of the month.  Part
    time: the hourly minimum (as published, or the daily minimum over the
    full-time hours times the days of the normal week when none is) times
    the contracted hours of those days.

    Returns:
        The bound, rounded to the cent.
    """
    days = _bound_days(rule, position.span)
    daily = rule.daily_for(position.category)
    part_time = position.part_time
    if part_time is None:
        return money(daily * days)
    hours, full = part_time
    published = (
        rule.hourly_for(full) if rule.publishes_hourly_for(position.category) else None
    )
    hourly = published or daily * rule.week_days / full
    return money(hourly * hours * days / rule.week_days)


def _exclusion(position: MonthPosition) -> MinimumBaseReason | None:
    """Return why the month of the worker has no minimum, if it has none.

    Returns:
        :attr:`MinimumBaseReason.MONTH_NOT_WORKED` for a month a vertical
        part time does not work; :attr:`MinimumBaseReason.INDEMNIFIED_MONTH`
        for a month an insurer indemnifies in full;
        :attr:`MinimumBaseReason.APPRENTICE` when art. 7 c. 5 excludes the
        worker; ``None`` otherwise.
    """
    if not position.worked:
        return MinimumBaseReason.MONTH_NOT_WORKED
    if position.indemnified:
        return MinimumBaseReason.INDEMNIFIED_MONTH
    if position.apprentice:
        return MinimumBaseReason.APPRENTICE
    return None


def _undetermined_reason(
    rule: MinimumBaseRule, position: MonthPosition
) -> MinimumBaseReason | None:
    """Return why the minimum of the run's month cannot be fixed, if so.

    Returns:
        The first reason, in the order of the checks; ``None`` when the run
        posts the pay of a fully employed month without absences, of a
        worker whose minimum is known, in a sector with a sourced day
        count.
    """
    reasons = (
        (
            rule.lowers_by_category and position.category is None,
            MinimumBaseReason.CATEGORY_UNKNOWN,
        ),
        (position.adds_to_month, MinimumBaseReason.PAY_ADDED_TO_MONTH),
        (position.span is not None, MinimumBaseReason.PARTIAL_MONTH),
        (position.absence or position.hourly, MinimumBaseReason.ABSENCE_IN_MONTH),
        (rule.monthly_days is None, MinimumBaseReason.MONTHLY_DAYS_UNSOURCED),
    )
    return next((reason for applies, reason in reasons if applies), None)


def _month_minimum(
    rule: MinimumBaseRule, position: MonthPosition
) -> Decimal | MinimumBaseReason:
    """Return the minimum of a fully employed month without absences.

    Returns:
        The daily minimum times the days of the month for full time, the
        hourly minimum times the hours of the month for part time (the
        weekly hours over the days of a month of normal weeks), or the
        reason the bundle cannot fix it.
    """
    reason = _undetermined_reason(rule, position)
    days = rule.monthly_days
    if reason is not None or days is None:
        return reason or MinimumBaseReason.MONTHLY_DAYS_UNSOURCED
    part_time = position.part_time
    if part_time is None:
        return money(rule.daily_for(position.category) * days)
    hours, full = part_time
    hourly = rule.hourly_for(full)
    if hourly is None or not rule.publishes_hourly_for(position.category):
        return MinimumBaseReason.HOURLY_MINIMUM_UNSOURCED
    return money(hourly * hours * days / rule.week_days)


def _daily_paid(
    rule: MinimumBaseRule, actual: Decimal, position: MonthPosition
) -> MinimumBase | None:
    """Return the minimum of a full-time worker paid by the day, if one.

    The operai agricoli are declared by the days worked or paid (UniEmens
    PosAgri ``<NumeroGiornate>``, code O): the minimum is the daily one
    times the days of presence, whatever the span of the month.

    Returns:
        The daily minimum times the days of presence; the bound of the
        month and :attr:`MinimumBaseReason.PRESENCE_DAYS_UNKNOWN` below it
        when the days are not stated; ``None`` for any other worker, an
        absence or pay added to the month.
    """
    if not position.hourly or position.category not in rule.daily_paid_categories:
        return None
    if position.absence or position.adds_to_month or position.part_time is not None:
        return None
    days = position.presence_days
    if days is None:
        bound = _bound(rule, position)
        if actual >= bound:
            return MinimumBase(actual, bound, MinimumBaseReason.ABOVE_MINIMUM)
        return MinimumBase(actual, bound, MinimumBaseReason.PRESENCE_DAYS_UNKNOWN)
    minimum = money(rule.daily_for(position.category) * days)
    reason = (
        MinimumBaseReason.RAISED_TO_MINIMUM
        if actual < minimum
        else MinimumBaseReason.ABOVE_MINIMUM
    )
    return MinimumBase(actual, minimum, reason, minimum)


def _resolve(
    rule: MinimumBaseRule, actual: Decimal, position: MonthPosition
) -> MinimumBase:
    """Return the minimum of the INPS base of a run, without its source.

    Returns:
        The minimum of :func:`resolve_minimum_base`, ``source`` left unset.
    """
    excluded = _exclusion(position)
    if excluded is not None:
        return MinimumBase(actual, actual, excluded)
    daily_paid = _daily_paid(rule, actual, position)
    if daily_paid is not None:
        return daily_paid
    bound = _bound(rule, position)
    compared = position.month_pay if position.adds_to_month else actual
    if compared >= bound:
        return MinimumBase(actual, bound, MinimumBaseReason.ABOVE_MINIMUM)
    if position.extra_month:
        return MinimumBase(actual, bound, MinimumBaseReason.EXTRA_MONTH)
    minimum = _month_minimum(rule, position)
    if isinstance(minimum, MinimumBaseReason):
        return MinimumBase(actual, bound, minimum)
    reason = (
        MinimumBaseReason.RAISED_TO_MINIMUM
        if actual < minimum
        else MinimumBaseReason.ABOVE_MINIMUM
    )
    return MinimumBase(actual, bound, reason, minimum)


def resolve_minimum_base(
    rule: MinimumBaseRule, actual: Decimal, position: MonthPosition
) -> MinimumBase:
    """Return the minimum of the INPS base of a run.

    The highest minimum the month can have is the daily minimum times the
    days of a fully paid month (27, the most days of a six-day week a month
    holds, when the count is not sourced; the days of a six-day week in the
    employed span when fewer), scaled to the part-time ratio: fewer paid days only
    lower it.  A base at or above it needs no day count.  A run that adds
    pay to a month is compared on the monthly pay of the worker instead.

    Args:
        rule: Minimum base rule of the year and sector.
        actual: INPS base of the run, pay chain and events.
        position: What the run pays of its month.

    Returns:
        The minimum, the reason, and the base it gives.
    """
    source = None if rule.provenance is None else rule.provenance.location
    return replace(_resolve(rule, actual, position), source=source)
