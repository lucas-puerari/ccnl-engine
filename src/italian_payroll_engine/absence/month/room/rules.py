"""The days of a month its absences hold, and the order they deduct in.

The daily quotas of a month can add up to more than its pay (27 Mondays to
Saturdays at 1/26) or to less (24 in February), whatever the events they come
from.  The sickness and the leaves the employer pays or tops up deduct first,
at their own quota; the leaves the employer does not pay (parental,
extraordinary) and the unpaid absences follow. In a covered month the
closing suspension takes the balance if no unpaid absence follows it.
"""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.absence.insured.extraordinary.inputs import (
    ExtraordinaryLeaveEvent,
)
from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
from italian_payroll_engine.absence.insured.inputs import (
    MaternityLeaveEvent,
    PaternityLeaveEvent,
)
from italian_payroll_engine.absence.insured.parental.hourly.inputs import (
    HourlyParentalLeaveEvent,
)
from italian_payroll_engine.absence.insured.parental.inputs import ParentalLeaveEvent
from italian_payroll_engine.absence.insured.permit.inputs import DisabilityPermitEvent
from italian_payroll_engine.absence.insured.recall.inputs import MilitaryRecallEvent
from italian_payroll_engine.absence.insured.rest.inputs import NursingRestEvent
from italian_payroll_engine.absence.insured.violence.inputs import (
    GenderViolenceLeaveEvent,
)
from italian_payroll_engine.absence.month.rules import month_method, payable
from italian_payroll_engine.absence.policies import verified_rules
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.models import DailyDivisorMethod
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

__all__ = [
    "HOURLY_SUSPENSIONS",
    "PAID_SUSPENSIONS",
    "UNPAID_LEAVES",
    "absence_method",
    "absent_days",
    "deduction_order",
    "held_days",
    "quota_days",
    "quota_per_absent_day",
    "suspended_days",
    "whole_days",
]

#: Leaves without pay from the employer, who may advance the INPS share.
UNPAID_LEAVES = (ParentalLeaveEvent, ExtraordinaryLeaveEvent)
#: Suspensions by the hour, on days that are paid for the rest.
HOURLY_SUSPENSIONS = (NursingRestEvent, HourlyParentalLeaveEvent)
_LISTED = (PaternityLeaveEvent, GenderViolenceLeaveEvent, DisabilityPermitEvent)
#: Suspensions with their own deduction and pay, in the days of the month.
PAID_SUSPENSIONS = (
    MaternityLeaveEvent,
    MilitaryRecallEvent,
    WorkInjuryEvent,
    *_LISTED,
    *HOURLY_SUSPENSIONS,
    *UNPAID_LEAVES,
)
_SPANS = (SicknessEpisode, MaternityLeaveEvent, MilitaryRecallEvent, *UNPAID_LEAVES)


def deduction_order(event: object) -> int | None:
    """Return the place of ``event`` among the absences of the month.

    Returns:
        0 for a sickness, 1 for a suspension the employer pays, 2 for a leave
        it does not, 3 for an unpaid absence; ``None`` for any other event.
    """
    if isinstance(event, SicknessEpisode):
        return 0
    if isinstance(event, UNPAID_LEAVES):
        return 2
    if isinstance(event, PAID_SUSPENSIONS):
        return 1
    return 3 if isinstance(event, AbsenceEvent) else None


def suspended_days(event: object, employed: tuple[date, date]) -> frozenset[date]:
    """Return the whole days of ``employed`` a suspension deducts.

    Returns:
        The days of a sickness or a suspension; the day of an injury, paid in
        full, and the days of a suspension by the hour are none of them, nor
        is an unpaid absence a suspension.
    """
    first, last = employed
    if isinstance(event, _LISTED):
        return frozenset(day for day in event.days if first <= day <= last)
    if not isinstance(event, (*_SPANS, WorkInjuryEvent)):
        return frozenset()
    span = event.within(first, last)
    if span is None:
        return frozenset()
    days = {span[0] + timedelta(days=n) for n in range((span[1] - span[0]).days + 1)}
    if isinstance(event, WorkInjuryEvent):
        days.discard(event.injury_on)
    return frozenset(days)


def whole_days(event: AbsenceEvent) -> tuple[date, ...]:
    """Return the days an unpaid absence holds whole.

    Returns:
        Its days, none for an absence of hours: neither ``working_days`` nor
        ``no_pay_due`` is stated.
    """
    return event.days if event.working_days is not None or event.no_pay_due else ()


def held_days(event: AbsenceEvent) -> tuple[date, ...]:
    """Return the days an unpaid absence leaves without anything to pay.

    Returns:
        Its whole days: a day of a few hours of absence is worked for the
        rest.  Every day of an absence at the rate of the caller.
    """
    return whole_days(event) if event.hourly_rate is None else event.days


def absent_days(
    events: tuple[object, ...], employed: tuple[date, date] | None
) -> frozenset[date]:
    """Return the days of the month the absences beside a sickness hold.

    Returns:
        The days of the suspensions other than a sickness and of the unpaid
        absences of whole days without the caller's rate; none without an
        employed month.
    """
    if employed is None:
        return frozenset()
    days: set[date] = set()
    for event in events:
        if isinstance(event, AbsenceEvent):
            days.update(whole_days(event) if event.hourly_rate is None else ())
        elif not isinstance(event, SicknessEpisode):
            days |= suspended_days(event, employed)
    return frozenset(days)


def absence_method(terms: HourlyTerms) -> DailyDivisorMethod | None:
    """Return the method the CCNL divides the month of an unpaid absence with.

    Returns:
        The verified method, ``None`` without one or an employed month.  It can
        differ from the quota of the suspensions (Lavoro domestico: 26, and 30
        for a sickness or a leave INPS pays).
    """
    if terms.employed is None:
        return None
    rules = verified_rules(terms, terms.employed[0])
    return None if isinstance(rules, str) else rules.daily_divisor_method


def quota_days(event: AbsenceEvent, terms: HourlyTerms) -> tuple[date, ...]:
    """Return the days whose pay prices an unpaid absence.

    Returns:
        For an absence stated in ``working_days``, those of its dates the daily
        divisor counts: a Sunday between two sides of a change weighs on none.
        All its dates for an absence of hours, or when none of them counts.
    """
    if event.working_days is None:
        return event.days
    week = terms.full_time_week_days
    method = month_method(absence_method(terms), week)
    return tuple(d for d in event.days if payable((d,), method, week)) or event.days


def quota_per_absent_day(terms: HourlyTerms) -> bool:
    """Return whether a clause deducts one daily quota for each day of absence.

    Returns:
        ``AbsenceRules.quota_per_absent_day`` of the verified rule, false
        without one or an employed month.
    """
    if terms.employed is None:
        return False
    rules = verified_rules(terms, terms.employed[0])
    return not isinstance(rules, str) and rules.quota_per_absent_day
