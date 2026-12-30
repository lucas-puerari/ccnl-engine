"""The absences of a month beside a sickness or another suspension.

:func:`month_room` reads the events of the run before the first is posted;
each event posted takes its deduction off the room, and :func:`rest_deductions`
gives the unpaid absences, posted last, what is left.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.month.models import MonthDeduction
from italian_payroll_engine.absence.month.policies import days_out, hours_left
from italian_payroll_engine.absence.month.room.models import MonthRoom, StretchQuota
from italian_payroll_engine.absence.month.room.quota.rules import (
    changed_limit,
    day_quota,
)
from italian_payroll_engine.absence.month.room.rules import (
    UNPAID_LEAVES,
    absence_method,
    deduction_order,
    held_days,
    quota_per_absent_day,
    suspended_days,
)
from italian_payroll_engine.absence.month.rules import (
    deduction_limit,
    month_in_kind,
    month_method,
    month_pay,
    outside_tfr,
    paid_quotas,
    payable,
    shares,
    span_days,
)
from italian_payroll_engine.absence.named.rules import paid_share_of
from italian_payroll_engine.absence.part_time.hours.rules import (
    days_worked,
    hours_notices,
)
from italian_payroll_engine.absence.policies import resolve_absence
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from collections.abc import Callable
    from datetime import date

    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

__all__ = ["insured_in_room", "month_room", "rest_deductions"]

_ZERO = Decimal(0)


def _derived(events: tuple[object, ...]) -> dict[int, AbsenceEvent]:
    """Return the unpaid absences without the caller's rate.

    Returns:
        The absences by position in ``events``.
    """
    return {
        i: e
        for i, e in enumerate(events)
        if isinstance(e, AbsenceEvent) and e.hourly_rate is None
    }


def month_room(
    events: tuple[object, ...],
    terms: HourlyTerms,
    insured: InsuredTerms | None,
    stretches: tuple[StretchQuota, ...] = (),
) -> MonthRoom | None:
    """Return the monthly deduction room for suspensions and unpaid absences.

    Args:
        events: The events of the run.
        terms: The hourly terms of the run, with the employed span.
        insured: What the suspensions of the run are paid with.
        stretches: The quota of a day on each stretch of a month whose terms
            change, in day order; empty for a month of one pay.

    Returns:
        The room, before any event is posted; ``None`` for a run without a
        monthly pay or a daily quota to deduct from it, and for a worker paid
        by the hour.
    """
    pay = month_pay(terms)
    if insured is None or insured.pay is None or insured.paid_by_the_hour:
        return None
    if terms.employed is None or pay <= _ZERO:
        return None
    quota, week = insured.pay.quota, terms.full_time_week_days
    month: set[date] = set(span_days(*terms.employed))
    suspensions = tuple(suspended_days(e, terms.employed) for e in events)
    held = set().union(*suspensions, *quota.ordinary_days.values())
    derived = _derived(events)
    unpaid = {
        day
        for e in derived.values()
        if e.no_pay_due and not paid_share_of(e, terms)
        for day in e.days
    }
    absent = {
        day for e in events if isinstance(e, AbsenceEvent) for day in held_days(e)
    }
    taken: set[date] = set()
    left: Decimal | int = payable(month - held - absent, quota.method, week)
    of_month: Decimal | int = payable(month, quota.method, week)
    if quota.method is DailyDivisorMethod.BY_HOURLY:
        hours = present(quota.daily_hours) * terms.day_share
        taken = {day for e in derived.values() for day in e.days}
        rest = month - held - (absent - taken)
        full = days_worked(rest, terms, quota.method, hours)
        left = hours_left(full, derived.values(), hours)
        of_month = days_worked(month, terms, quota.method, hours)
    paid = paid_quotas(left, per_day=quota_per_absent_day(terms))
    out = days_out(terms, quota.method)
    by_hours = quota.method is DailyDivisorMethod.BY_HOURLY and terms.hours_changes
    a_day = stretches[-1].quota if stretches else day_quota(insured.pay)
    limit = deduction_limit(pay, a_day, paid, of_month, out)
    if sum(map(len, quota.ordinary_days.values())) == quota.divisor:
        limit = pay
    if stretches and not by_hours:
        days = [day for day in month if payable((day,), quota.method, week)]
        gone = tuple(day for day in days if day in held | absent | taken)
        there = tuple(day for day in days if day not in held | absent)
        limit = changed_limit(pay, stretches, gone, there, paid, out)
    of_absence = absence_method(terms) if derived else None
    whole = month_method(of_absence or quota.method, week)
    return MonthRoom(
        pay=pay,
        limit=money(limit),
        days_left=left,
        covered=not payable(month - held - unpaid, whole, None),
        last_leave=None if derived else last_suspension(events, suspensions, stretches),
    )


def last_suspension(
    events: tuple[object, ...],
    days: tuple[frozenset[date], ...],
    stretches: tuple[StretchQuota, ...],
) -> int | None:
    """Return the last daily suspension in deduction order.

    Returns:
        The event index, or ``None`` for no suspension or an unchanged month
        with one suspension other than sickness or a closing unpaid leave.
    """
    leaves = [
        (deduction_order(e) or 0, min(held), i)
        for i, (e, held) in enumerate(zip(events, days, strict=True))
        if held
    ]
    if not leaves:
        return None
    last = max(leaves)[2]
    if (
        not stretches
        and len(leaves) == 1
        and not isinstance(events[last], (SicknessEpisode, *UNPAID_LEAVES))
    ):
        return None
    return last


def insured_in_room(
    insured: InsuredTerms | None,
    room: MonthRoom | None,
    index: int,
    *,
    final: bool = True,
    cash_only: bool = False,
) -> InsuredTerms | None:
    """Return the terms of a leave with what it may deduct.

    Args:
        insured: What the suspensions of the run are paid with.
        room: The room of the month, ``None`` without a limit.
        index: Position of the leave in the events of the run.
        final: Whether this is the last part of the leave.
        cash_only: In a partly paid month, cap at cash left rather than reserving
            quotas for the days paid (the historical limit for paid suspensions).

    Returns:
        The terms with the room left in their pay, and whether the leave takes
        all of it; ``insured`` itself without a room.
    """
    if room is None or insured is None or insured.pay is None:
        return insured
    rest = final and room.covered and index == room.last_leave
    left = max(room.pay - room.taken, _ZERO) if cash_only else room.left
    pay = replace(insured.pay, room=left, takes_rest=rest)
    return replace(insured, pay=pay)


def rest_deductions(
    events: tuple[object, ...],
    terms: HourlyTerms,
    room: MonthRoom,
    on_its_days: Callable[[AbsenceEvent], HourlyTerms],
) -> dict[int, MonthDeduction]:
    """Return what the unpaid absences deduct after the other suspensions.

    A covered month needs no quota: the absences share the rest by their days.
    Otherwise each deducts its quota, all of them no more than the room.  The
    allowances no quota counts stay, as in a month wholly in one suspension.

    Args:
        events: The events of the run.
        terms: The hourly terms of the run.
        room: What the other suspensions left.
        on_its_days: The terms of the days of an absence, whose quota it is.

    Returns:
        The deductions by position in ``events``; empty when the quotas hold.
    """
    derived = _derived(events)
    if not derived:
        return {}
    notices: dict[int, CalculationIssue] = {}
    if room.covered:
        weights = tuple(Decimal(len(event.days)) for event in derived.values())
    else:
        weights = tuple(
            money(resolve_absence(e, own).amount * (1 - paid_share_of(e, own)))
            for e, own in ((e, on_its_days(e)) for e in derived.values())
        )
        total = sum(weights, _ZERO)
        notices = hours_notices(derived, terms, room.taken + total, room.pay)
        if total <= room.left:
            return {
                i: MonthDeduction(None, False, room.pay, room.days_left, notice=notice)
                for i, notice in notices.items()
            }
    counted = replace(terms, holiday_paid=True)

    def part_of(value: Decimal) -> tuple[Decimal, ...]:
        return shares(money(value * room.left / room.pay), weights)

    parts = zip(
        shares(room.left, weights),
        part_of(month_in_kind(terms)),
        part_of(outside_tfr(counted)),
        strict=True,
    )
    return {
        i: MonthDeduction(
            cash,
            room.covered,
            room.pay,
            room.days_left,
            in_kind=kind,
            outside_tfr=outside,
            notice=notices.get(i),
            rest=True,
        )
        for i, (cash, kind, outside) in zip(derived, parts, strict=True)
    }
