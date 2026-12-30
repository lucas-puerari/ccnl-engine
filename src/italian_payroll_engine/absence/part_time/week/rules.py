"""Allocate equivalent full-time days to certified dates for ordinary pay only."""

from __future__ import annotations

from datetime import timedelta
from decimal import ROUND_DOWN, Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.compensation.proration.rules import payable_days
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from collections.abc import Mapping
    from datetime import date

    from italian_payroll_engine.sickness.term.rules import DailyQuota


READING = "equivalent_full_time_week_under_dlgs_81_2015_art_7_2"


def dates(first: date, last: date) -> tuple[date, ...]:
    """List the dates of a closed interval.

    Returns:
        Dates in chronological order, empty if the interval is reversed.
    """
    return tuple(first + timedelta(days=n) for n in range((last - first).days + 1))


def equivalent_days(
    quota: DailyQuota,
    employed: tuple[date, date],
    roster: frozenset[int],
    absent: set[date],
    holidays: frozenset[date],
    protected: set[date],
    *,
    whole_month: bool,
) -> dict[date, tuple[date, ...]]:
    """Return the divisor dates assigned to each absence date of the pay period.

    A complete roster week is evaluated across month boundaries, but its units
    attach only to a reported date in the same week and pay period. Return no
    plan if no week or whole-month rule applies. A protected accident day and
    the earlier days of its week cannot be inferred as unpaid.

    Returns:
        Divisor dates by reported date, empty when the convention does not
        apply.
    """
    first, last = employed
    month = set(dates(first, last))
    scheduled = {d for d in month if d.weekday() in roster and d not in holidays}
    full = whole_month and bool(scheduled) and scheduled <= absent
    period = month & absent
    if not period or quota.method not in {
        DailyDivisorMethod.BY_22,
        DailyDivisorMethod.BY_25,
        DailyDivisorMethod.BY_26,
    }:
        return {}
    expanded = _week_dates(period, absent, roster, holidays, protected) & month
    if not expanded and not full:
        return {}
    owners: dict[date, list[date]] = {d: [] for d in sorted(period)}
    debit = [
        d
        for d in sorted(period | expanded)
        if payable_days(quota.method, d, d, quota.rest_day)
    ]
    # Keep one quota of pay unless the roster is absent for the whole month.
    limit = min(int(quota.divisor) - int(not full), len(debit))
    for day in debit[:limit]:
        same_week = period & set(dates(_monday(day), _monday(day) + timedelta(days=6)))
        anchor = min(same_week, key=lambda d: (abs((d - day).days), d))
        owners[anchor].append(day)
    if full:
        anchor = max(period)
        owners[anchor].extend([anchor] * (int(quota.divisor) - limit))
    return {day: tuple(assigned) for day, assigned in owners.items()}


def _week_dates(
    period: set[date],
    absent: set[date],
    roster: frozenset[int],
    holidays: frozenset[date],
    protected: set[date],
) -> set[date]:
    """Find covered Monday-to-Sunday weeks.

    Returns:
        The dates of those weeks after any protected accident day.
    """
    mondays = {_monday(d) for d in period}
    expanded: set[date] = set()
    for monday in mondays:
        week = set(dates(monday, monday + timedelta(days=6)))
        scheduled = {d for d in week if d.weekday() in roster and d not in holidays}
        if scheduled & absent and scheduled <= absent | protected:
            cutoff = max(week & protected, default=monday - timedelta(days=1))
            expanded.update(d for d in week if d > cutoff)
    return expanded


def deduction_bounds(
    allocation: Mapping[date, tuple[date, ...]],
    first: date,
    last: date,
    off: frozenset[date] = frozenset(),
) -> tuple[Decimal, Decimal]:
    """Find the cumulative units at the boundaries of a slice.

    Returns:
        Units before the first date and through the last date, respectively.
    """
    before = through = 0
    for day, assigned in allocation.items():
        if day > last:
            break
        through += sum(d not in off for d in assigned)
        if day < first:
            before = through
    return Decimal(before), Decimal(through)


def inferred_days(
    allocation: Mapping[date, tuple[date, ...]], first: date, last: date
) -> frozenset[date]:
    """List the days a slice deducts only to complete its week.

    A waiting day that is not paid whole costs the worker its own quota: the
    rest of the week is not lost with it (art. 7 c. 1, D.Lgs. 81/2015).

    Returns:
        The divisor dates assigned to the slice that nobody reported.
    """
    return frozenset(
        assigned
        for day, dates_of_day in allocation.items()
        if first <= day <= last
        for assigned in dates_of_day
        if assigned != day
    )


def limited_top_up(
    supplement: Decimal, target: Decimal, offset: Decimal, factor: Decimal
) -> Decimal:
    """Keep a lost-pay top-up within its rounded gross or net target.

    Returns:
        The supplement as calculated, less any excess due to cent rounding or
        offsets. An insurer amount cannot itself be cut by the employer.
    """
    if money((supplement + offset) * factor) <= money(target * factor):
        return supplement
    return max(Decimal(0), (target - offset).quantize(Decimal("0.01"), ROUND_DOWN))


def _monday(day: date) -> date:
    """Find the calendar week containing the date.

    Returns:
        The Monday of that week.
    """
    return day - timedelta(days=day.weekday())
