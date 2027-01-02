"""Contractual part-time shares for earnings measured in qualifying days."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.full_time.rules import part_time_ratio

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_ONE = Decimal(1)


def week_share(request: PeriodCalculationRequest) -> Decimal:
    """Return the share of the full-time week the roster works, in days.

    Art. 18 normally spreads the week over six days unless another full-time
    week is stated.

    Returns:
        One without a roster of the week.
    """
    pattern = request.work_pattern
    if pattern is None or pattern.weekday_hours is None:
        return _ONE
    full_days = request.full_time_week_days or 6
    return min(_ONE, Decimal(sum(map(bool, pattern.weekday_hours))) / full_days)


def presence_shares(
    enabled: bool, request: PeriodCalculationRequest
) -> tuple[Decimal, Decimal]:
    """Split reduced attendance days from reduced hours per attended day.

    Without a roster assume the short hours are horizontal. A roster may
    reduce both the working days of the week and the active months of the
    year.

    Returns:
        The annual day share and the average hours share of an attended day.
        Both are one for agreements that do not opt in.
    """
    if not enabled:
        return _ONE, _ONE
    hours = part_time_ratio(request) or _ONE
    pattern = request.work_pattern
    if pattern is None:
        return _ONE, hours
    week = week_share(request)
    year_share = _ONE if pattern.months is None else Decimal(len(pattern.months)) / 12
    return week * year_share, min(_ONE, hours / week)
