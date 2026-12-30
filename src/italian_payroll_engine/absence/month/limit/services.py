"""The limit of the absences of a month, from the hourly terms of the run."""

from __future__ import annotations

from calendar import monthrange
from dataclasses import replace
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.hour.rules import share_on
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.month.limit.rules import (
    MonthLimit,
    hours_deducted,
    touched,
)
from italian_payroll_engine.absence.month.policies import (
    day_quota,
    days_out,
    hours_left,
)
from italian_payroll_engine.absence.month.rules import payable, span_days
from italian_payroll_engine.absence.part_time.hours.rules import days_worked, own_week
from italian_payroll_engine.absence.policies import day_base, pay_divided
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from collections.abc import Callable, Collection, Iterable
    from datetime import date

    from italian_payroll_engine.absence.inputs import AbsenceEvent
    from italian_payroll_engine.absence.models import AbsenceRules
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

__all__ = ["OnItsDays", "month_limit"]

_SIXTH_PLACE = Decimal("0.000001")
#: The hourly terms of the days of an absence.
type OnItsDays = Callable[[AbsenceEvent], HourlyTerms]


def _day_of(
    terms: HourlyTerms,
    rules: AbsenceRules,
    widest: AbsenceEvent,
    day: date,
    rate: Decimal,
) -> tuple[Decimal | None, Decimal]:
    """Return the hours of a day of the worker and what it is paid.

    Returns:
        ``daily_hours`` at his ratio for a CCNL that deducts by the hour and the
        mean of the days of a vertical part time that states them, both at the
        rate of an hour; otherwise no hours and the daily quota.  In a month
        whose hours change, whose pay is a mean, the full-time quota at the
        ratio the month ends with.
    """
    week = own_week(terms)
    if rules.daily_divisor_method is DailyDivisorMethod.BY_HOURLY:
        hours = present(rules.daily_hours) * terms.day_share
        return hours, hours * rate
    if terms.hours_changes:
        full_time = replace(terms, part_time=False, hours_changes=())
        whole = day_quota(day_base(widest, full_time, rules), rules, day)
        return None, whole * terms.day_share
    if week is None or not terms.vertical:
        return None, day_quota(day_base(widest, terms, rules), rules, day)
    hours = sum(week, Decimal(0)) / sum(1 for h in week if h)
    return hours, hours * rate


def _worth(
    day: date,
    widest: AbsenceEvent,
    terms: HourlyTerms,
    rules: AbsenceRules,
    on_its_days: OnItsDays,
) -> Decimal:
    """Return what ``day`` is paid at the level and the hours in force on it.

    Returns:
        Its daily quota, or its hours at the rate of the day for a CCNL that
        deducts by the hour.
    """
    event = replace(
        widest, event_date=day, end_date=None, hours=Decimal(1), working_days=1
    )
    own = on_its_days(event)
    if rules.daily_divisor_method is DailyDivisorMethod.BY_HOURLY:
        hours = present(rules.daily_hours) * share_on(day, terms)
        return hours * pay_divided(event, own, rules).rate
    return day_quota(day_base(event, own, rules), rules, day)


def _weighed(
    absences: Iterable[AbsenceEvent],
    terms: HourlyTerms,
    rules: AbsenceRules,
    on_its_days: OnItsDays,
    rate: Decimal,
) -> tuple[AbsenceEvent, ...]:
    """Return the absences with the hours of the month's rate each is worth.

    Args:
        absences: The unpaid absences without the caller's rate.
        terms: The hourly terms of the run.
        rules: The verified absence rule of a CCNL that deducts by the hour.
        on_its_days: The terms of the days of an absence.
        rate: What an hour of the month deducts.

    Returns:
        The absences as stated; in a month whose hours change each hour
        weighs what the dates of its absence deduct for it.
    """
    if not terms.hours_changes:
        return tuple(absences)
    return tuple(
        replace(e, hours=e.hours * pay_divided(e, on_its_days(e), rules).rate / rate)
        for e in absences
    )


def month_limit(
    absences: Collection[AbsenceEvent],
    amounts: tuple[Decimal, ...],
    terms: HourlyTerms,
    rules: AbsenceRules,
    month: tuple[date, ...],
    absent: frozenset[date],
    *,
    widest: AbsenceEvent,
    rate: Decimal,
    divided: Decimal,
    cap: Decimal,
    on_its_days: OnItsDays,
) -> MonthLimit:
    """Return the most the absences of the month deduct.

    Args:
        absences: The unpaid absences without the caller's rate.
        amounts: What each deducts at the quota of the CCNL.
        terms: The hourly terms of the run.
        rules: The verified absence rule of the CCNL.
        month: The days of the employed span of the month.
        absent: The days the absences of the month hold whole.
        widest: The absence whose quota divides the most pay: a strike can
            divide less than the others, and the month pays them all.
        rate: What an hour of ``widest`` deducts.
        divided: Pay of the run the quotas divide.
        cap: Pay of the run.
        on_its_days: The terms of the days of an absence.

    Returns:
        The limit, on the days of the divisor or on the hours of the worker.
        In a month whose hours change the one quota some clauses leave is that
        of the longest day no absence touches.
    """
    out = 0
    method = rules.daily_divisor_method
    if terms.schedule_covered:
        start = month[0].replace(day=1)
        month = span_days(
            start, start.replace(day=monthrange(start.year, start.month)[1])
        )
    else:
        out = days_out(terms, method)
    first = next(iter(absences)).event_date
    hours, quota = _day_of(terms, rules, widest, first, rate)

    worth: dict[date, Decimal] = {}
    if terms.hours_changes:
        days = (d for d in month if payable((d,), method, terms.full_time_week_days))
        worth = {day: _worth(day, widest, terms, rules, on_its_days) for day in days}

    def count(days: Iterable[date]) -> Decimal | int:
        if not worth:
            return days_worked(days, terms, method, hours)
        total = sum((worth.get(day, Decimal(0)) for day in days), Decimal(0))
        return (total / quota).quantize(_SIXTH_PLACE, rounding=ROUND_HALF_UP)

    free = set(month) - touched(absences, absent, month)
    left, worked = count(set(month) - absent), count(free)
    one: Decimal | int = 1
    if terms.hours_changes:
        longest = [
            max((count((day,)) for day in days), default=0)
            for days in (free, set(month) - absent)
        ]
        one = longest[0] or longest[1] or 1
    of_hours = hours_deducted(absences, amounts)
    if method is DailyDivisorMethod.BY_HOURLY:
        others = absent - {day for event in absences for day in event.days}
        own = _weighed(absences, terms, rules, on_its_days, rate)
        left = worked = hours_left(count(set(month) - others), own, present(hours))
        of_hours = Decimal(0)
    return MonthLimit(
        pay=divided,
        quota=quota,
        month=count(month),
        left=left,
        worked=worked,
        hours=of_hours,
        per_day=rules.quota_per_absent_day,
        cap=cap,
        one=one,
        out=out,
    )
