"""What a day worked in a month of absences is paid, and the notice on its week."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.month.rules import week_of_five
from italian_payroll_engine.absence.policies import verified_rules
from italian_payroll_engine.absence.unit.rules import DAILY_DIVISORS
from italian_payroll_engine.compensation.proration.rules import (
    month_working_days,
    payable_days,
)
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Mapping
    from datetime import date

    from italian_payroll_engine.absence.inputs import AbsenceEvent
    from italian_payroll_engine.absence.models import AbsenceRules
    from italian_payroll_engine.absence.policies import AbsenceQuota
    from italian_payroll_engine.working_time.hourly.policies import (
        HourlyBase,
        HourlyTerms,
    )

__all__ = [
    "FIVE_DAY_WEEK",
    "day_quota",
    "days_out",
    "five_day_notice",
    "hours_left",
]

#: Notice of a week stated as five days to a CCNL that divides by 26.
FIVE_DAY_WEEK = "absence_week_of_five_twenty_sixths"


def day_quota(base: HourlyBase, rules: AbsenceRules, day: date) -> Decimal:
    """Return the pay of one payable day the limit leaves to a day worked.

    Args:
        base: The pay a day of absence divides
            (:func:`~italian_payroll_engine.absence.policies.day_base`).
        rules: The verified absence rule of the CCNL.
        day: A day of the month.

    Returns:
        The daily quota of a CCNL that deducts by the day.
    """
    method = rules.daily_divisor_method
    if method is DailyDivisorMethod.BY_MONTH_HOURS:
        return base.monthly / month_working_days(day)
    return base.monthly / DAILY_DIVISORS[method]


def days_out(terms: HourlyTerms, method: DailyDivisorMethod) -> int:
    """Return the payable days of the month a hire or an end already deducted.

    Args:
        terms: The hourly terms of the run, with the employed span.
        method: Daily divisor method of the CCNL.

    Returns:
        The Mondays to Fridays of the calendar month out of the employment
        when the CCNL deducts their hours from the monthly pay
        (``AbsenceRules.part_month_less_hours``); 0 for any other CCNL.
    """
    if terms.employed is None or method is not DailyDivisorMethod.BY_HOURLY:
        return 0
    first, last = terms.employed
    rules = verified_rules(terms, first)
    if isinstance(rules, str) or not rules.part_month_less_hours:
        return 0
    return int(month_working_days(first)) - payable_days(method, first, last)


def hours_left(
    days: Decimal | int, absences: Iterable[AbsenceEvent], hours: Decimal
) -> Decimal:
    """Return the days worked in a month whose absences are stated in hours.

    Args:
        days: Payable days nothing but ``absences`` may hold.
        absences: The unpaid absences, each with its ``hours``.
        hours: Hours of one payable day.

    Returns:
        ``days`` less the hours of absence, in days; never negative.
    """
    absent = sum((event.hours for event in absences), Decimal(0))
    return max(days - absent / hours, Decimal(0))


def _in_days(event: AbsenceEvent, quota: AbsenceQuota) -> AbsenceEvent:
    """Return an absence with its working days, those its hours fill included.

    Returns:
        ``event`` itself when it states them or its hours fill none.
    """
    if not quota.held_to or quota.held_to % 1:
        return event
    return replace(event, working_days=int(quota.held_to))


def five_day_notice(
    derived: Mapping[int, AbsenceEvent],
    quotas: Mapping[int, AbsenceQuota],
    limit: Callable[[int], Decimal],
    last: date,
) -> dict[int, CalculationIssue]:
    """Return the notice on weeks stated as five days under a 26 divisor.

    Args:
        derived: The absences without the caller's rate, by position.
        quotas: The quota of each.
        limit: The most the month lets them deduct when they cover a number
            of days more, the Saturdays not stated.
        last: Last employed day of the month.

    Returns:
        The notice of all of them, on the first; empty without one.
    """
    weeks = {
        i: six
        for i, quota in quotas.items()
        if quota.method is DailyDivisorMethod.BY_26
        and (six := week_of_five(_in_days(derived[i], quota), last)) is not None
    }
    if not weeks:
        return {}
    first = min(weeks)
    held = {i: present(_in_days(derived[i], quotas[i]).working_days) for i in weeks}
    stated, counted = sum(held.values()), sum(weeks.values())
    # What a day of each deducts, at the hours of the worker on its dates.
    day = {
        i: quotas[i].hourly_rate * derived[i].hours / days for i, days in held.items()
    }
    low, high = (
        min(
            money(sum((n * day[i] for i, n in days.items()), Decimal(0))),
            limit(sum(days.values()) - stated),
        )
        for days in (held, weeks)
    )
    message = (
        f"the CCNL deducts a day of absence at 1/26 of the month, which counts "
        f"the days from Monday to Saturday, and the absences from "
        f"{derived[first].event_date} hold {stated} working days: they deduct "
        f"{low}, {counted} days with the Saturdays would deduct {high}, "
        f"{high - low} more; the days "
        "stated are right when the Saturday was worked or paid, otherwise end the "
        "absence on the Saturday (AbsenceEvent.end_date) and count it in "
        "AbsenceEvent.working_days; a payroll that withholds the hours states "
        "their rate in AbsenceEvent.hourly_rate"
    )
    issue = CalculationIssue(
        code=FIVE_DAY_WEEK,
        message=message,
        status=CalculationStatus.PROVISIONAL,
        capability="absence",
        cause=IssueCause.CONDITION,
        blocks=False,
    )
    return {first: issue}
