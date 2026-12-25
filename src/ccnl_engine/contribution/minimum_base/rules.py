"""Minimum INPS base of a run: the CCNL pay and the daily minimale.

The base contributions are computed on is never below two floors (INPS
circ. 6/2026 par. 1):

- the pay of the collective agreement (D.L. 338/1989 art. 1 c. 1), read in
  the comparatively most representative CCNL of the category (L. 549/1995
  art. 2 c. 25).  The engine computes the pay of the CCNL of the request
  from its tables, so this floor is the pay chain itself; whether that CCNL
  is the most representative one of the category is not a fact the engine
  holds;
- the minimum daily pay of D.L. 463/1983 art. 7 c. 1 on the 26 days of a
  fully paid month, or for part time the hourly minimum of D.Lgs. 81/2015
  art. 11 c. 1 on its hours (the weekly ones over those 26 days).

Art. 7 c. 5 excludes apprentices; it keeps the operai agricoli from the
adjustment to 9.50%, so their minimum is the 51.70 of Tabella A (INPS circ.
6/2026, allegato 1, note 2), while their part time takes the hourly minimum
of 58.13 x 6/39 (circ. 43/2026 par. 5).  Declared by the days worked, one
paid by the hour has the daily minimum times the days of presence.  Domestic
work has its own hourly contributions.  A month a vertical
part time does not work pays no hour, so it has no minimum; nor does a
month whose employed days are all a maternity leave or a work-injury
inability after the injury day, credited with figurative contributions
(D.Lgs. 151/2001 art. 25; the injury day is paid by the employer).  The pay compared is
the INPS base of the run that posts the monthly pay of a fully employed
month.  A month INPS or INAIL pays a benefit in has no minimum
(circ. 6/2026 par. 1; UniEmens ``<RispettoMinimale>``).  Any other is counted
on the days paid (:mod:`~ccnl_engine.contribution.minimum_base.day.rules`).
A base below the highest minimum of the month is undetermined, and the run not
payable, when the possible counts give different bases or none is known.

An extra month is contributed on its pay, on top of the minimum of the month,
and so are its ratei and the leave of the end of the employment
(:mod:`~ccnl_engine.contribution.minimum_base.end.rules`): no source says for
every employee whether they count toward it (limitation
``inps_minimum_extra_month``).
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.contribution.minimum_base.day.rules import span_dates, working_days
from ccnl_engine.contribution.minimum_base.models import MonthPosition
from ccnl_engine.contribution.minimum_base.results import MinimumBase, MinimumBaseReason
from ccnl_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.contribution.minimum_base.models import MinimumBaseRule

__all__ = ["resolve_minimum_base"]

#: Most days of a six-day week a calendar month holds (31 days from Monday).
_MOST_MONTH_DAYS = 27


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
    return most if span is None else min(most, working_days(span_dates(span)))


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
        The first reason, in the order of the checks; ``None`` when the
        hours or the possible days the run pays of its month are known, of a
        worker whose minimum is known, in a sector with a sourced day count.
    """
    part_time = position.part_time is not None
    absent = position.absent
    reasons = (
        (
            rule.lowers_by_category and position.category is None,
            MinimumBaseReason.CATEGORY_UNKNOWN,
        ),
        (position.adds_to_month, MinimumBaseReason.PAY_ADDED_TO_MONTH),
        (position.hourly, MinimumBaseReason.PAID_BY_THE_HOUR),
        (position.unread is not None, position.unread),
        (part_time and position.span is not None, MinimumBaseReason.PARTIAL_MONTH),
        (part_time and absent.hours is None, absent.reason),
        (rule.monthly_days is None, MinimumBaseReason.MONTHLY_DAYS_UNSOURCED),
    )
    return next((reason for applies, reason in reasons if applies), None)


def _counted(
    rule: MinimumBaseRule, result: MinimumBase, position: MonthPosition
) -> MinimumBase:
    """Return the minimum of the days or of the hours paid of the month.

    Args:
        rule: Minimum base rule of the year and sector.
        result: The pay of the month, below the highest minimum it can have.
        position: What the run pays of its month.

    Returns:
        ``result`` with the daily minimum times the days paid for full time,
        the hourly minimum times the hours paid for part time (the weekly
        hours over the days of a month of normal weeks, less those absent);
        with the reason the minimum cannot be fixed, and the base of each
        count when the possible counts of the days give two.
    """
    reason, month = _undetermined_reason(rule, position), result.actual
    if reason is not None:
        return replace(result, reason=reason)
    most = _bound_days(rule, position.span)
    days: int | None = None
    hours: Decimal | None = None
    if position.part_time is None:
        daily = rule.daily_for(position.category)
        paid = position.absent.days_paid(most)
        minima = [money(daily * count) for count in paid]
        reason = position.absent.reason
        if reason is not None and month < minima[0] != minima[1]:
            bases = tuple((n, max(month, m)) for n, m in zip(paid, minima, strict=True))
            return replace(result, reason=reason, counts=bases)
        minimum, days = minima[0], paid[0]
    else:
        weekly, full = position.part_time
        hourly = rule.hourly_for(full)
        if hourly is None or not rule.publishes_hourly_for(position.category):
            return replace(result, reason=MinimumBaseReason.HOURLY_MINIMUM_UNSOURCED)
        left = position.absent.hours_paid(weekly * most / rule.week_days)
        minimum, hours = money(hourly * left), money(left)
    if month >= minimum:
        return replace(result, minimum=minimum)
    result = replace(result, reason=MinimumBaseReason.RAISED_TO_MINIMUM)
    if position.span is None and not position.absent.any:
        days = hours = None
    return replace(result, minimum=minimum, days=days, hours=hours)


def _daily_paid(
    rule: MinimumBaseRule, month: Decimal, position: MonthPosition
) -> MinimumBase | None:
    """Return the minimum of a full-time worker paid by the day, if one.

    The operai agricoli (UniEmens PosAgri ``<NumeroGiornate>``, code O) and the
    home workers (circ. 6/2026 par. 3.3) are declared by the days worked or paid:
    the minimum is the daily one times them, whatever the span of the month.

    Returns:
        The daily minimum times the days of presence; the bound of the
        month and :attr:`MinimumBaseReason.PRESENCE_DAYS_UNKNOWN` below it
        when the days are not stated; ``None`` for any other worker, an
        absence or pay added to the month.
    """
    daily = position.hourly and position.category in rule.daily_paid_categories
    absent = position.suspended or position.absent.any
    beside = absent or position.adds_to_month or position.part_time is not None
    if beside or not (daily or position.by_days):
        return None
    days = position.presence_days
    if days is None:
        bound, reason = _bound(rule, position), MinimumBaseReason.ABOVE_MINIMUM
        if month < bound:
            reason = MinimumBaseReason.PRESENCE_DAYS_UNKNOWN
        return MinimumBase(month, bound, reason, compared=month)
    minimum = money(rule.daily_for(position.category) * days)
    reason = (
        MinimumBaseReason.RAISED_TO_MINIMUM
        if month < minimum
        else MinimumBaseReason.ABOVE_MINIMUM
    )
    return MinimumBase(month, minimum, reason, minimum, compared=month)


def _monthly(
    rule: MinimumBaseRule, month: Decimal, position: MonthPosition
) -> MinimumBase:
    """Return the minimum of the pay ``month`` of a worker paid by the month.

    Returns:
        ``month`` reaching the bound needs no minimum; the pay beside a month
        and that of a month with a benefit have none; else the minimum of
        the days paid, or the reason it cannot be fixed.
    """
    compared = position.month_pay if position.adds_to_month else month
    result = MinimumBase(
        month,
        _bound(rule, position),
        MinimumBaseReason.ABOVE_MINIMUM,
        compared=compared,
    )
    only_end = position.adds_to_month and position.end_pay and not month
    if compared >= result.bound:
        return result
    if position.extra_month or only_end:
        return replace(result, reason=MinimumBaseReason.EXTRA_MONTH)
    if position.benefit and not position.adds_to_month:
        return replace(result, reason=MinimumBaseReason.BENEFIT_PAID)
    return _counted(rule, result, position)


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
    end_pay = position.end_pay
    month = actual - end_pay
    found = _daily_paid(rule, month, position) or _monthly(rule, month, position)
    minimum = None if found.minimum is None else found.minimum + end_pay
    counts = tuple((days, base + end_pay) for days, base in found.counts)
    return replace(
        found, actual=actual, minimum=minimum, end_pay=end_pay, counts=counts
    )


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
