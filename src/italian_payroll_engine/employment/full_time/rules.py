"""The full-time week of an employment, its part-time ratio and its days.

The non-convivente is paid by the hour (table C of the CCNL of 28 October
2025, "valori orari"); the bundle states the minimum as the pay of its full
week, "8 ore giornaliere [...] per un totale di 40 ore settimanali" (art. 14
c. 1 lett. b), with the hourly divisor of that week times 52 over 12
(chiarimento a verbale 1).  The full time is therefore a rule of the CCNL, not
a fact of the household: unstated, the run takes the week of the divisor
(``time_supplements.hourly_divisor_weekly_hours``), so a worker of 20 hours is
paid 20 hours of the table without a further input.  The convivente has monthly
values (table A) and no rule to proportion them, so its CCNL states no such
week and keeps the fact, but for a job two workers share: each is paid "in
ragione della prestazione lavorativa effettivamente eseguita" (art. 8 c. 4), the
share of the monthly value its hours are of those of the job
(:class:`~italian_payroll_engine.employment.sharing.inputs.SharedWeeklyHours`).  A
stated
full time is kept; contracted hours above the CCNL week keep the missing full time
(the excess is overtime or another regime, the caller states which).
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.employment.sharing.inputs import SharedWeeklyHours

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.employment.fact.inputs import WorkPattern
    from italian_payroll_engine.employment.inputs import Employment
    from italian_payroll_engine.period.context.agreement.services import RunContract
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = [
    "hours_changes",
    "is_vertical",
    "part_time_ratio",
    "with_contract_full_time",
]

#: Days of the full-time week when the request does not state them.
_WEEK_DAYS = 5


def _ratio(weekly: WeeklyHours | None, full: WeeklyHours | None) -> Decimal | None:
    if weekly is None or full is None or weekly.value >= full.value:
        return None
    return Decimal(weekly.value) / Decimal(full.value)


def part_time_ratio(
    request: PeriodCalculationRequest | Employment,
) -> Decimal | None:
    """Return the weekly over the full-time hours of a part-time worker.

    Returns:
        The ratio below one, ``None`` for a full-time worker or when either
        hours are not stated.
    """
    return _ratio(request.weekly_hours, request.full_time_weekly_hours)


def hours_changes(
    request: PeriodCalculationRequest,
) -> tuple[tuple[date, Decimal], ...]:
    """Return the weekly over the full-time hours from each day they change on.

    Returns:
        The first day of the month and the days of ``month_segments`` with other
        hours, each with its ratio, one at full time; empty for a month whose
        hours do not change.
    """
    found: list[tuple[date, Decimal]] = []
    for segment in request.month_segments:
        hours = segment.weekly_hours
        share = _ratio(hours, request.full_time_weekly_hours) or Decimal(1)
        if not found or share != found[-1][1]:
            found.append((segment.starts_on, share))
    return tuple(found) if len(found) > 1 else ()


def is_vertical(pattern: WorkPattern | None, week_days: int | None) -> bool:
    """Return whether a work pattern is that of a vertical or mixed part time.

    Args:
        pattern: The stated pattern, ``None`` without one.
        week_days: Days of the full-time week, five when not stated.

    Returns:
        True for a pattern that states the months worked, or hours on fewer
        days than the full-time week; false for fewer hours on all its days, a
        horizontal part time, and without a pattern.
    """
    if pattern is None:
        return False
    hours = pattern.weekday_hours
    if pattern.months is not None or hours is None:
        return True
    return sum(1 for h in hours if h) < (week_days or _WEEK_DAYS)


def with_contract_full_time(
    request: PeriodCalculationRequest, contract: RunContract
) -> PeriodCalculationRequest:
    """Return ``request`` with the full-time week of its domestic CCNL.

    Returns:
        ``request`` whose ``full_time_weekly_hours`` is the week of the CCNL
        divisor, or that of a shared job without one, when the CCNL is
        domestic, the weekly hours are stated and within that week, and the
        full time is not stated; else ``request``, also for a pay that does
        not depend on the hours.
    """
    hours = request.weekly_hours
    rules = contract.ccnl.work_rules
    supplements = None if rules is None else rules.time_supplements
    flat = contract.ccnl.parameters.flat_pay_max_weekly_hours is not None
    week = (
        None if supplements is None or flat else supplements.hourly_divisor_weekly_hours
    )
    if week is None and not flat and isinstance(hours, SharedWeeklyHours):
        week = hours.job_hours
    if (
        hours is None
        or week is None
        or request.full_time_weekly_hours is not None
        or contract.year_rules.domestic_contributions is None
        or hours.value > week
    ):
        return request
    return replace(request, full_time_weekly_hours=WeeklyHours(week))
