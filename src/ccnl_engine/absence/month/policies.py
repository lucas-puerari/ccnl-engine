"""What a day worked in a month of absences is paid, and the notice on its week."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.models import DailyDivisorMethod
from ccnl_engine.absence.month.rules import week_of_five
from ccnl_engine.absence.policies import verified_rules
from ccnl_engine.absence.unit.rules import DAILY_DIVISORS
from ccnl_engine.compensation.proration.rules import month_working_days, payable_days
from ccnl_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.types import present
from ccnl_engine.working_time.hourly.components import SENIORITY

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable, Mapping
    from datetime import date

    from ccnl_engine.absence.inputs import AbsenceEvent
    from ccnl_engine.absence.models import AbsenceRules
    from ccnl_engine.absence.policies import AbsenceQuota
    from ccnl_engine.working_time.hourly.policies import HourlyBase, HourlyTerms

__all__ = [
    "FIVE_DAY_WEEK",
    "day_quota",
    "days_out",
    "five_day_notice",
    "hours_left",
    "quota_pay",
]

#: Notice of a week stated as five days to a CCNL that divides by 26.
FIVE_DAY_WEEK = "absence_week_of_five_twenty_sixths"


def day_quota(
    base: HourlyBase,
    rules: AbsenceRules,
    terms: HourlyTerms,
    day: date,
    *,
    in_days: bool,
) -> Decimal:
    """Return the pay of one payable day the limit leaves to a day worked.

    Args:
        base: The pay a day of absence divides
            (:func:`~ccnl_engine.absence.policies.day_base`).
        rules: The verified absence rule of the CCNL.
        terms: The hourly terms of the run.
        day: A day of the month.
        in_days: Whether an absence of the month is stated in working days.

    Returns:
        The daily quota, ``daily_hours`` at the hourly one for a CCNL that
        deducts by the hour; zero, so that the pay alone limits the absences,
        for a part-timer there, or whose absences are all stated in hours.
    """
    method = rules.daily_divisor_method
    by_hour = method is DailyDivisorMethod.BY_HOURLY
    if terms.part_time and (by_hour or not in_days):
        return Decimal(0)
    if by_hour:
        return base.monthly / base.divisor * present(rules.daily_hours)
    if method is DailyDivisorMethod.BY_MONTH_HOURS:
        return base.monthly / month_working_days(day)
    return base.monthly / DAILY_DIVISORS[method]


def quota_pay(quota: AbsenceQuota, terms: HourlyTerms) -> Decimal:
    """Return the pay of the run the quotas of the CCNL divide.

    The quota base can leave out an allowance the month pays (Logistica
    maneggio denaro), which then pays no day worked, or count a benefit in
    kind (the board of a live-in domestic worker), which is no cash.

    Returns:
        The elements of the quota base in the pay chain of the run.
    """
    chain = present(terms.pay_chain)
    codes = {code for code, _ in quota.base.components}
    paid = sum((v for a, v in chain.allowances if a.code in codes), chain.base)
    return paid + (chain.seniority if SENIORITY in codes else Decimal(0))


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


def hours_left(days: int, absences: Iterable[AbsenceEvent], hours: Decimal) -> Decimal:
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
        and (six := week_of_five(derived[i], last)) is not None
    }
    if not weeks:
        return {}
    first = min(weeks)
    stated = sum(int(quotas[i].units) for i in weeks)
    counted = sum(weeks.values())
    day = quotas[first].base.monthly / DAILY_DIVISORS[DailyDivisorMethod.BY_26]
    low, high = (min(money(n * day), limit(n - stated)) for n in (stated, counted))
    message = (
        f"the CCNL deducts a day of absence at 1/26 of the month, which counts "
        f"the days from Monday to Saturday, and the absences from "
        f"{derived[first].event_date} state {stated} working days: they deduct "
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
