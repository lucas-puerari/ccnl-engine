"""The days a worker has in a month, counted with the hours of each.

A CCNL that deducts by the hour leaves a day worked its hours, so the limit on
the absences of a month has to know them.  ``Employment.work_pattern`` states
them for a part-timer (``WorkPattern.weekday_hours``).  Without it a day has
the hours of the full-time day at his ratio, 4 of 8 at 20 hours of 40, and
:func:`hours_notices` names the pattern when the absences take more than half of
the pay: on other hours the limit could be another one.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.month.rules import payable
from italian_payroll_engine.absence.policies import applied_rules
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus

if TYPE_CHECKING:
    from collections.abc import Iterable, Mapping
    from datetime import date

    from italian_payroll_engine.absence.inputs import AbsenceEvent
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

__all__ = ["DAY_HOURS_TAKEN_AS_EVEN", "days_worked", "hours_notices", "own_week"]

#: Notice of the hours of a day of a part-timer who does not state them.
DAY_HOURS_TAKEN_AS_EVEN = "part_time_day_hours_taken_as_even"
_SIXTH_PLACE = Decimal("0.000001")


def own_week(terms: HourlyTerms) -> tuple[Decimal, ...] | None:
    """Return the hours of the seven weekdays of a part-timer, Monday first.

    Returns:
        ``WorkPattern.weekday_hours``; ``None`` for a full-time worker or when
        they are not stated.
    """
    if not terms.part_time or terms.pattern is None:
        return None
    return terms.pattern.weekday_hours


def days_worked(
    days: Iterable[date],
    terms: HourlyTerms,
    method: DailyDivisorMethod,
    hours: Decimal | None,
) -> Decimal | int:
    """Return how many days the worker has on ``days``.

    Args:
        days: Calendar days.
        terms: The hourly terms of the run.
        method: Daily divisor method of the CCNL.
        hours: Hours of one day of the worker, ``None`` to count days alone;
            of no use in a month whose hours change.

    Returns:
        The hours stated for ``days`` over ``hours``, or in a month whose hours
        change, where none can be stated, the days at the ratio in force on
        each, to the sixth place; the days the divisor counts when all have the
        same hours.
    """
    full_week = terms.full_time_week_days
    week, changes = own_week(terms), terms.hours_changes
    if not changes and (week is None or hours is None):
        return payable(days, method, full_week)
    if week is not None and hours is not None:
        total = sum((week[day.weekday()] for day in days), Decimal(0)) / hours
        return total.quantize(_SIXTH_PLACE, rounding=ROUND_HALF_UP)
    total = Decimal(0)
    for day in days:
        share = next(share for start, share in reversed(changes) if start <= day)
        total += payable((day,), method, full_week) * share / terms.day_share
    return total.quantize(_SIXTH_PLACE, rounding=ROUND_HALF_UP)


def hours_notices(
    absences: Mapping[int, AbsenceEvent],
    terms: HourlyTerms,
    deducted: Decimal,
    pay: Decimal,
) -> dict[int, CalculationIssue]:
    """Return the notice on absences of a worker whose hours are not stated.

    Args:
        absences: The unpaid absences of the month by position, at least one.
        terms: The hourly terms of the run.
        deducted: What the absences of the month deduct before its limit.
        pay: Pay of the month.

    Returns:
        The provisional notice, on the first; empty for a full-time worker,
        with the hours stated, up to half of the pay, or when an absence deducts
        daily quotas, which has its own
        (:mod:`~italian_payroll_engine.absence.part_time.rules`).
    """
    first = min(absences)
    rules = applied_rules(absences[first], terms)
    part_time = terms.part_time or bool(terms.hours_changes)
    if not part_time or own_week(terms) is not None or isinstance(rules, str):
        return {}
    by_hour = rules.daily_divisor_method is DailyDivisorMethod.BY_HOURLY
    in_days = any(event.working_days is not None for event in absences.values())
    if (in_days and not by_hour) or deducted * 2 <= pay:
        return {}
    remedy = (
        "; they cannot be stated in a month whose weekly hours change"
        if terms.hours_changes
        else "; state them in Employment.work_pattern (WorkPattern.weekday_hours)"
    )
    message = (
        f"the absences from {absences[first].event_date} deduct more than half of "
        "the pay of a part-timer whose hours of each weekday are not stated: the "
        "days worked are taken as those of the full-time week, all of the same "
        f"hours{remedy}"
    )
    issue = CalculationIssue(
        code=DAY_HOURS_TAKEN_AS_EVEN,
        message=message,
        status=CalculationStatus.PROVISIONAL,
        fact="work_pattern",
        capability="absence",
        blocks=False,
    )
    return {first: issue}
