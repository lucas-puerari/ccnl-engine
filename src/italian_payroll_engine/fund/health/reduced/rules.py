"""The workers whose contractual fund takes its reduced shares.

Two clauses reduce the shares of a fund: a short part time (Multiservizi
art. 66: below 20 hours a week) and the vertical or mixed part time of a
sub-sector (Fondo Est regulation par. 4.1.2: the school canteens).
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.proration.hourly_rules import hourly_ratio
from italian_payroll_engine.employment.full_time.rules import is_vertical
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.fund.health.models import ContractualFund
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["owes_reduced_shares"]


def owes_reduced_shares(
    fund: ContractualFund, request: PeriodCalculationRequest
) -> bool:
    """Return whether the reduced shares of ``fund`` apply to the worker.

    Returns:
        True when the worker works at most ``reduced_up_to_weekly_hours`` a
        week, or on a vertical or mixed part time for an employer of one of
        ``reduced_pattern_subsectors``.
    """
    limit, hours = fund.reduced_up_to_weekly_hours, request.weekly_hours
    if limit is not None and hours is not None and Decimal(hours.value) <= limit:
        return True
    return request.employer.subsector in fund.reduced_pattern_subsectors and (
        _vertical_or_mixed(request)
    )


def _vertical_or_mixed(request: PeriodCalculationRequest) -> bool:
    """Return whether the worker is on a vertical or mixed part time.

    Returns:
        True with a ``work_pattern`` that states the months worked, or fewer
        hours than the full time on fewer days than its week.
    """
    pattern = request.work_pattern
    if not is_vertical(pattern, request.full_time_week_days):
        return False
    return present(pattern).months is not None or (
        hourly_ratio(request.weekly_hours, request.full_time_weekly_hours) < 1
    )
