"""The ratei a run computed on its own pays with its month."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.calendar.services import effective_calendar
from italian_payroll_engine.extra_month.monthly.inputs import MonthlyRateiEvent
from italian_payroll_engine.extra_month.monthly.rules import month_ratei, monthly_days
from italian_payroll_engine.extra_month.qualification.services import (
    run_non_accruing_days,
    worker_accrual_rule,
)
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.run.models import PayrollRun

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.calendar.models import WorkCalendar
    from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
    from italian_payroll_engine.extra_month.models import MonthAccrualRule
    from italian_payroll_engine.extra_month.parental.services import KindDays
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.year.competence.inputs import CompetenceYearPlan

__all__ = ["paid_days", "run_ratei", "year_ratei"]


def run_ratei(
    request: PeriodCalculationRequest, ccnl: CCNL
) -> tuple[ExtraMonthAccrual, ...]:
    """Return the ratei the month of the run pays by consent.

    Returns:
        One for each extra month, on a run with a :class:`MonthlyRateiEvent`;
        none otherwise, and none in the month the employment ends, whose ratei
        the end pays with the others.
    """
    month, period = request.period_id, request.employment_period
    ended_on = None if period is None else period.ended_on
    ends = ended_on is not None and (ended_on.year, ended_on.month) == (
        month.year,
        month.month,
    )
    if ends or not any(isinstance(e, MonthlyRateiEvent) for e in request.events):
        return ()
    return month_ratei(
        effective_calendar(ccnl, month.year, None).extra_months,
        date(month.year, month.month, 1),
        period,
        worker_accrual_rule(ccnl, request.level_code, request.category),
        run_non_accruing_days(request, ccnl),
        request.work_pattern,
    )


def paid_days(request: PeriodCalculationRequest) -> KindDays:
    """Return the days whose ratei the months paid, on a run that pays its own.

    Returns:
        The days of the month of the run and those its opening state keeps, by
        extra month; empty on a run without a :class:`MonthlyRateiEvent`.
    """
    own = monthly_days(request.events)
    if not own:
        return {}
    windows = request.opening_state.accrual.extra_month_windows
    return {
        kind: own.union(*(w.kind_non_accruing_days for w in windows if w.kind is kind))
        for kind in ExtraMonthKind
    }


def year_ratei(
    plan: CompetenceYearPlan,
    year: WorkCalendar,
    rule: MonthAccrualRule,
    non_accruing: frozenset[date],
) -> tuple[dict[str, tuple[ExtraMonthAccrual, ...]], frozenset[date]]:
    """Return the ratei the months of a year plan pay by consent.

    Returns:
        The ratei by run id and the days they are of, without the month the
        employment ends in, whose ratei the end pays.
    """
    period = plan.employment.employment_period
    ended_on = None if period is None else period.ended_on
    months = {
        event.event_date.replace(day=1)
        for facts in plan.facts_by_run.values()
        for event in facts.events
        if isinstance(event, MonthlyRateiEvent)
    }
    months -= set() if ended_on is None else {ended_on.replace(day=1)}
    ratei = {
        PayrollRun.regular(month.year, month.month).run_id: month_ratei(
            year.extra_months,
            month,
            period,
            rule,
            non_accruing,
            plan.employment.work_pattern,
        )
        for month in months
    }
    return ratei, monthly_days(MonthlyRateiEvent(month) for month in months)
