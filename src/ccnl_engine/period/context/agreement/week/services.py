"""The CCNL of a run on the week of its worker: divisor, days and rota."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.working_time.flat_pay.rules import flat_pay_divisor
from ccnl_engine.working_time.rota.rules import with_rota
from ccnl_engine.working_time.week.role.rules import with_role_week
from ccnl_engine.working_time.week.rules import (
    with_level_divisor,
    with_week_days,
    with_week_divisor,
)

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.employment.category.models import WorkerCategory
    from ccnl_engine.period.requests import PeriodCalculationRequest

__all__ = ["with_worker_week"]


def with_worker_week(
    ccnl: CCNL, request: PeriodCalculationRequest, category: WorkerCategory | None
) -> CCNL:
    """Return the CCNL with the hours of the worker's week.

    The divisor of the level, of a flat pay and of the week of a role come
    before the one of the full-time week, which reads the level and the
    ``category``; then the days of the week and the rota.

    Returns:
        The CCNL the pay of the run is divided by.
    """
    level, full_time = request.level_code, request.full_time_weekly_hours
    own = with_level_divisor(ccnl, level, request.category)
    flat = flat_pay_divisor(own, request.weekly_hours, level)
    of_role = with_role_week(
        flat, full_time, request.held_roles, request.employer.subsector
    )
    divided = with_week_divisor(of_role, full_time, category, level)
    return with_rota(with_week_days(divided, request.full_time_week_days), request.rota)
