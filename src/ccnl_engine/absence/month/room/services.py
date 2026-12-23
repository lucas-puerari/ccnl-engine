"""The absences of a month beside a sickness or another suspension.

:func:`month_room` reads the events of the run before the first is posted;
each event posted takes its deduction off the room, and :func:`rest_deductions`
gives the unpaid absences, posted last, what is left.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.absence.inputs import AbsenceEvent
from ccnl_engine.absence.models import DailyDivisorMethod
from ccnl_engine.absence.month.models import MonthDeduction
from ccnl_engine.absence.month.policies import hours_left
from ccnl_engine.absence.month.room.models import MonthRoom
from ccnl_engine.absence.month.room.rules import (
    UNPAID_LEAVES,
    absence_method,
    held_days,
    quota_per_absent_day,
    suspended_days,
)
from ccnl_engine.absence.month.rules import (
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
from ccnl_engine.absence.policies import paid_share_of, resolve_absence
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.types import present

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.absence.insured.rules import MonthPay
    from ccnl_engine.absence.insured.services import InsuredTerms
    from ccnl_engine.working_time.hourly.policies import HourlyTerms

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


def _day_quota(pay: MonthPay, terms: HourlyTerms) -> Decimal:
    """Return the pay of a day worked.

    Returns:
        The daily quota, the hours of a day for a CCNL that deducts by the hour;
        0 there for a part-time worker, whose day has other hours.
    """
    if pay.quota.daily_hours is not None and terms.part_time:
        return _ZERO
    return pay.monthly / pay.quota.divisor * (pay.quota.daily_hours or 1)


def month_room(
    events: tuple[object, ...], terms: HourlyTerms, insured: InsuredTerms | None
) -> MonthRoom | None:
    """Return what the leaves without employer pay may deduct in the month.

    Args:
        events: The events of the run.
        terms: The hourly terms of the run, with the employed span.
        insured: What the suspensions of the run are paid with.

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
    held = {day for e in events for day in suspended_days(e, terms.employed)}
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
    left: Decimal | int = payable(month - held - absent, quota.method, week)
    if quota.method is DailyDivisorMethod.BY_HOURLY:
        others = absent - {day for e in derived.values() for day in e.days}
        days = payable(month - held - others, quota.method, week)
        left = hours_left(days, derived.values(), present(quota.daily_hours))
    of_month = payable(month, quota.method, week)
    paid = paid_quotas(left, per_day=quota_per_absent_day(terms))
    limit = deduction_limit(pay, _day_quota(insured.pay, terms), paid, of_month)
    leaves = {i: e for i, e in enumerate(events) if isinstance(e, UNPAID_LEAVES)}
    of_absence = absence_method(terms) if derived else None
    whole = month_method(of_absence or quota.method, week)
    return MonthRoom(
        pay=pay,
        limit=money(limit),
        days_left=left,
        covered=not payable(month - held - unpaid, whole, None),
        last_leave=max(leaves, key=lambda i: (leaves[i].started_on, i))
        if leaves and not derived
        else None,
    )


def insured_in_room(
    insured: InsuredTerms | None, room: MonthRoom | None, index: int
) -> InsuredTerms | None:
    """Return the terms of a leave with what it may deduct.

    Args:
        insured: What the suspensions of the run are paid with.
        room: The room of the month, ``None`` without a limit.
        index: Position of the leave in the events of the run.

    Returns:
        The terms with the room left in their pay, and whether the leave takes
        all of it; ``insured`` itself without a room.
    """
    if room is None or insured is None or insured.pay is None:
        return insured
    rest = room.covered and index == room.last_leave
    pay = replace(insured.pay, room=room.left, takes_rest=rest)
    return replace(insured, pay=pay)


def rest_deductions(
    events: tuple[object, ...], terms: HourlyTerms, room: MonthRoom
) -> dict[int, MonthDeduction]:
    """Return what the unpaid absences deduct after the other suspensions.

    A covered month needs no quota: the absences share the rest by their days.
    Otherwise each deducts its quota, all of them no more than the room.  The
    allowances no quota counts stay, as in a month wholly in one suspension.

    Returns:
        The deductions by position in ``events``; empty when the quotas hold.
    """
    derived = _derived(events)
    if not derived:
        return {}
    if room.covered:
        weights = tuple(Decimal(len(event.days)) for event in derived.values())
    else:
        weights = tuple(
            money(resolve_absence(e, terms).amount * (1 - paid_share_of(e, terms)))
            for e in derived.values()
        )
        if sum(weights, _ZERO) <= room.left:
            return {}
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
            rest=True,
        )
        for i, (cash, kind, outside) in zip(derived, parts, strict=True)
    }
