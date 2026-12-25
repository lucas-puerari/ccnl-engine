"""The limit of the absences of a month, from the hourly terms of the run."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.models import DailyDivisorMethod
from ccnl_engine.absence.month.limit.rules import MonthLimit, hours_deducted, touched
from ccnl_engine.absence.month.policies import day_quota, days_out, hours_left
from ccnl_engine.absence.part_time.hours.rules import days_worked, own_week
from ccnl_engine.absence.policies import day_base
from ccnl_engine.types import present

if TYPE_CHECKING:
    from collections.abc import Collection, Iterable
    from datetime import date

    from ccnl_engine.absence.inputs import AbsenceEvent
    from ccnl_engine.absence.models import AbsenceRules
    from ccnl_engine.working_time.hourly.policies import HourlyTerms

__all__ = ["month_limit"]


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
        whole = day_quota(
            day_base(widest, replace(terms, part_time=False), rules), rules, day
        )
        return None, whole * terms.day_share
    if week is None or not terms.vertical:
        return None, day_quota(day_base(widest, terms, rules), rules, day)
    hours = sum(week, Decimal(0)) / sum(1 for h in week if h)
    return hours, hours * rate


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

    Returns:
        The limit, on the days of the divisor or on the hours of the worker.
        In a month whose hours change the one quota some clauses leave is that
        of the longest day no absence touches.
    """
    method = rules.daily_divisor_method
    first = next(iter(absences)).event_date
    hours, quota = _day_of(terms, rules, widest, first, rate)

    def count(days: Iterable[date]) -> Decimal | int:
        return days_worked(days, terms, method, hours)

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
        left = worked = hours_left(count(set(month) - others), absences, present(hours))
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
        out=days_out(terms, method),
    )
