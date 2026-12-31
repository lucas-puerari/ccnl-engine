"""The CCNL of a run on the week of its worker: divisor, days and rota."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.working_time.flat_pay.rules import flat_pay_divisor
from italian_payroll_engine.working_time.overtime.role.rules import with_role_overtime
from italian_payroll_engine.working_time.overtime.supplementary.rules import (
    with_daily_share,
)
from italian_payroll_engine.working_time.rota.rules import with_rota
from italian_payroll_engine.working_time.week.role.rules import with_role_week
from italian_payroll_engine.working_time.week.rules import (
    with_level_divisor,
    with_week_days,
    with_week_divisor,
)

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

#: Days of the full-time week when the request does not state them.
_WEEK_DAYS = 5

__all__ = ["with_role_hours", "with_worker_week"]


def with_worker_week(
    ccnl: CCNL, request: PeriodCalculationRequest, category: WorkerCategory | None
) -> CCNL:
    """Return the CCNL with the hours of the worker's week.

    The divisor of the level and of a flat pay come before the one of the
    full-time week, which reads the level and the ``category``; then the days of
    the week and the rota.

    Returns:
        The CCNL the pay of the run is divided by.
    """
    level, full_time = request.level_code, request.full_time_weekly_hours
    own = with_level_divisor(ccnl, level, request.category)
    flat = flat_pay_divisor(own, request.weekly_hours, level)
    divided = with_week_divisor(flat, full_time, category, level)
    return with_rota(with_week_days(divided, request.full_time_week_days), request.rota)


def with_role_hours(
    ccnl: CCNL, request: PeriodCalculationRequest, category: WorkerCategory | None
) -> CCNL:
    """Return the CCNL with the week and the overtime of the role and the day.

    It comes after the rules of the sub-sector, whose pay, divisor and bands are
    those the role changes.

    Returns:
        The CCNL of the hours of the role.
    """
    roles = request.held_roles
    week = with_role_week(
        ccnl, request.full_time_weekly_hours, roles, request.employer.subsector
    )
    own = with_role_overtime(week, roles, category)
    return with_daily_share(own, _daily_hours(request))


def _daily_hours(request: PeriodCalculationRequest) -> Decimal | None:
    """Return the mean hours of a working day of the worker.

    Returns:
        The weekly hours over the days of the pattern, else over those of the
        full-time week, five when not stated; ``None`` without weekly hours.
    """
    if request.weekly_hours is None:
        return None
    pattern = request.work_pattern
    hours = None if pattern is None else pattern.weekday_hours
    worked = 0 if hours is None else sum(1 for h in hours if h)
    days = worked or request.full_time_week_days or _WEEK_DAYS
    return request.weekly_hours.value / days
