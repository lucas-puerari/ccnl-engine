"""Notice shares measured in calendar days, working days or scheduled hours."""

from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.termination.notice.workdays.rules import period_months
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.termination.notice.rules import NoticePeriod
    from italian_payroll_engine.termination.notice.services import NoticeTerms

__all__ = ["pay_basis", "scheduled_hours"]

_DAY = timedelta(days=1)
_ZERO = Decimal(0)


def scheduled_hours(
    period: NoticePeriod, terms: NoticeTerms, first: date, last: date
) -> Decimal:
    """Sum the stated schedule in an inclusive interval.

    Returns:
        The scheduled hours excluding holidays and absences.
    """
    pattern = present(terms.work_pattern)
    weekdays = present(pattern.weekday_hours)
    total = _ZERO
    for offset in range((last - first).days + 1):
        day = first + timedelta(days=offset)
        if pattern.works_in(day.month) and period.counts(day):
            if terms.holidays is not None and terms.holidays.is_holiday(day):
                continue
            total += weekdays[day.weekday()]
    return total


def pay_basis(
    period: NoticePeriod, terms: NoticeTerms, ended: date
) -> tuple[Decimal, Decimal, Decimal]:
    """Return full monthly pays, unworked units and total units of the notice.

    Scheduled-hour bands use the worker's monthly divisor and actual hours
    rather than allocating pay evenly across the days of a nonuniform week.
    A calendar band with a conventional hours quota prices the whole term
    over the full-time divisor and prorates it by the remaining calendar days.

    Returns:
        The monthly pays of the whole term and the missing and total units.
    """
    if not period.band.scheduled_hours:
        hours = period.band.indemnity_hours
        return (
            period_months(period, terms.week_days)
            if hours is None
            else hours / present(terms.full_time_month_hours),
            Decimal(period.unworked_days(ended)),
            Decimal(period.counted),
        )
    whole = scheduled_hours(period, terms, period.first_day, period.last_day)
    limit = min(period.last_day, period.ends_by or period.last_day)
    missing = scheduled_hours(period, terms, max(period.first_day, ended + _DAY), limit)
    return whole / present(terms.month_hours), missing, whole
