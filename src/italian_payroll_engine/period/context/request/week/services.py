"""Give the run the full-time week of its CCNL when the employment states none."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.fact.inputs import WeeklyHours

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["with_default_week"]


def with_default_week(
    request: PeriodCalculationRequest, ccnl: CCNL
) -> tuple[PeriodCalculationRequest, bool]:
    """Supply the full-time week of ``ccnl`` only when no hours are stated.

    A part time without its full time keeps the missing fact: its share of the
    pay is not a default.

    Returns:
        The request and whether its full-time week comes from the CCNL.
    """
    rules = ccnl.work_rules
    supplements = None if rules is None else rules.time_supplements
    default = None if supplements is None else supplements.default_week
    stated = request.weekly_hours or request.full_time_weekly_hours
    if default is None or stated is not None:
        return request, False
    period = request.employment_period
    hours = default.hours_for(
        None if period is None else period.started_on, request.employer.subsector
    )
    return replace(request, full_time_weekly_hours=WeeklyHours(hours)), True
