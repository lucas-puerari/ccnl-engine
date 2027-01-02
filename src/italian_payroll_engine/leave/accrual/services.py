"""The facts of a run the accrual of its month reads."""

from __future__ import annotations

import calendar
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.absence.insured.accrual.rules import unaccrued_days
from italian_payroll_engine.absence.insured.parental.inputs import ParentalLeaveEvent
from italian_payroll_engine.apprenticeship.progress.rules import request_half
from italian_payroll_engine.compensation.entry.absences.rules import daily_hours
from italian_payroll_engine.employment.apprentice.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.full_time.rules import part_time_ratio
from italian_payroll_engine.employment.inputs import FixedTerm, Permanent
from italian_payroll_engine.employment.rota.inputs import roles_with_rota
from italian_payroll_engine.extra_month.injury.rules import late_injury_days
from italian_payroll_engine.leave.accrual.abolished.rules import (
    DEFAULT_ABOLISHED_DAYS,
    festivities_served,
)
from italian_payroll_engine.leave.accrual.absence.services import month_absences
from italian_payroll_engine.leave.accrual.absence.weekly.rules import whole_days
from italian_payroll_engine.leave.accrual.models import AccrualFacts
from italian_payroll_engine.leave.accrual.patron.rules import patron_permit_day
from italian_payroll_engine.leave.accrual.rules import month_service, worked_weeks
from italian_payroll_engine.leave.accrual.sickness.months.rules import (
    sick_month_adjustment,
)
from italian_payroll_engine.leave.accrual.sickness.services import (
    leave_cut,
    ordinary_sick_days,
)
from italian_payroll_engine.leave.hours.services import month_ratio
from italian_payroll_engine.seniority.services import seniority_months_at

if TYPE_CHECKING:
    from italian_payroll_engine.leave.models import LeaveRules
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["accrual_facts"]


def _idle_days(request: PeriodCalculationRequest) -> frozenset[date]:
    """Return the days of the month a vertical part time does not work.

    Returns:
        Every day of a month outside ``WorkPattern.months``, else none.
    """
    month, pattern = request.period_id, request.work_pattern
    if pattern is None:
        return frozenset()
    last = calendar.monthrange(month.year, month.month)[1]
    return pattern.idle_days(
        date(month.year, month.month, 1), date(month.year, month.month, last)
    )


def _week_hours(request: PeriodCalculationRequest) -> tuple[Decimal, ...]:
    """Return the hours of each weekday, Monday first.

    Returns:
        The stated pattern; without one, an hour on each day of the full-time
        week, which only says that the day is worked.
    """
    pattern = request.work_pattern
    if pattern is not None and pattern.weekday_hours is not None:
        return pattern.weekday_hours
    full = request.full_time_week_days or 5
    return tuple(Decimal(1) if n < full else Decimal(0) for n in range(7))


def vertical_week_ratio(
    request: PeriodCalculationRequest, rules: LeaveRules
) -> Decimal | None:
    """Return the share of the full-time week a vertical part time works.

    Returns:
        The days with hours over the days of the full-time week; ``None``
        without a pattern, when every day is worked, or when stated hours
        establish full time and the CCNL counts a fixed leave week.
    """
    weekly, full_time = request.weekly_hours, request.full_time_weekly_hours
    if (
        rules.ferie_week_days is not None
        and weekly is not None
        and full_time is not None
        and weekly.value >= full_time.value
    ):
        return None
    pattern = request.work_pattern
    if pattern is None or pattern.weekday_hours is None:
        return None
    full = request.full_time_week_days or 5
    worked = sum(hours > 0 for hours in pattern.weekday_hours)
    return Decimal(worked) / Decimal(full) if worked < full else None


def _sick_twelfths(ctx: RunContext, rules: LeaveRules) -> Decimal:
    """Return the optional annual sickness adjustment in twelfths.

    Returns:
        The twelfths removed this month, or zero without the clause.
    """
    accrual = rules.ferie_accrual
    if accrual is None or accrual.sickness_after_six_months is None:
        return Decimal(0)
    return sick_month_adjustment(ctx)


def _scheduled_hours(ctx: RunContext) -> tuple[Decimal, ...]:
    """Use the hours of the worker's scheduled days.

    Returns:
        The stated daily pattern, or the scheduled days at the stated or
        contractual day length used to recognise whole-day permits.
    """
    request, contract = ctx.request, ctx.contract
    week = _week_hours(request)
    if (
        request.work_pattern is not None
        and request.work_pattern.weekday_hours is not None
    ):
        return week
    work = contract.ccnl.work_rules
    absence = None if work is None else work.absence_rules
    if (
        request.weekly_hours is None
        and request.full_time_weekly_hours is None
        and absence is not None
        and absence.daily_hours is not None
    ):
        day_hours = absence.daily_hours
    else:
        day_hours = daily_hours(
            request, contract.ccnl, contract.level, contract.tctx.competence
        )
    return tuple(hours * day_hours for hours in week)


def _weekly_work(
    ctx: RunContext, rules: LeaveRules, idle: frozenset[date]
) -> tuple[int, tuple[date, ...]]:
    """Read the calendar of weeks worked for a weekly credit.

    Returns:
        The weeks worked and the non-work days needed by a subsequent run.
    """
    if not any(p.worked_week_hours is not None for p in rules.permits):
        return 0, ()
    request = ctx.request
    month = ctx.contract.tctx.competence
    week = _scheduled_hours(ctx)
    calendar_days = ctx.repo.load_national_holidays()
    holidays = frozenset().union(
        *(calendar_days.in_year(year) for year in range(month.year - 1, month.year + 2))
    )
    absent = (
        whole_days(request.events, week, holidays | idle)
        | idle
        | frozenset(ctx.opening.accrual.leave.weekly_absent_days)
    )
    count = worked_weeks(
        month.year,
        month.month,
        request.employment_period,
        absent | holidays,
        week,
        close_on_exit=True,
        include_sunday=True,
    )
    last = month.replace(day=calendar.monthrange(month.year, month.month)[1])
    unfinished = last - timedelta(days=(last.weekday() + 1) % 7)
    pending = tuple(sorted(day for day in absent if day > unfinished))
    return count, pending


def accrual_facts(ctx: RunContext, rules: LeaveRules) -> AccrualFacts:
    """Return the facts the accrual of the run's month reads.

    Returns:
        The days served, the employer size, the hire date, the seniority,
        the part-time ratio, the full-time week and the patron day.  Under
        a CCNL that keeps the hours of each period the ratio is that of the
        whole month, a change inside it included.  A month a vertical part
        time does not work (``WorkPattern.months``) is not served, as for
        the extra months: the treatment follows the work done (D.Lgs.
        81/2015 art. 7 c. 2).
    """
    request = ctx.request
    idle = _idle_days(request)
    absences = [e for e in request.events if isinstance(e, AbsenceEvent)]
    # An extraordinary leave, a recall, an unpaid parental leave accrue no leave.
    suspended = frozenset(
        day for event in absences if event.suspends_accrual for day in event.days
    ).union(unaccrued_days(request.events, ctx.contract.ccnl), idle)
    parental = frozenset(
        event.started_on + timedelta(days=n)
        for event in request.events
        if isinstance(event, ParentalLeaveEvent)
        for n in range((event.ended_on - event.started_on).days + 1)
    )
    month, period = request.period_id, request.employment_period
    week = request.full_time_weekly_hours
    known = all(e.suspends_accrual is not None for e in absences)
    competence = ctx.contract.tctx.competence
    unpaid = month_absences(ctx, suspended)
    abolished = next((p for p in rules.permits if p.abolished_festivities), None)
    days = DEFAULT_ABOLISHED_DAYS if abolished is None else abolished.abolished_days
    scheduled = festivities_served(
        competence,
        period,
        unpaid.whole | suspended,
        _week_hours(request),
        days=days,
        patron=None if abolished is None else request.employer.patron_saint_day,
    )
    # Commercio art. 193: past day 180 of an injury the permits stop too.
    late = late_injury_days(request.events, ctx.contract.ccnl, request.seniority)
    off = unpaid.whole | suspended | late
    cut = leave_cut(ctx)
    ratio = part_time_ratio(request)
    if rules.period_hours is not None:
        ratio = month_ratio(request)
    weeks, weekly_absent_days = _weekly_work(ctx, rules, idle)
    return AccrualFacts(
        year=month.year,
        month=month.month,
        service=month_service(month.year, month.month, period, suspended, known=known),
        employment=month_service(month.year, month.month, period, idle, known=True),
        unpaid_share=unpaid.share,
        parental_share=month_absences(ctx, suspended | parental).share,
        # Only the buckets with ``unpaid_days_unserved`` read the paid days.
        paid=month_service(month.year, month.month, period, off, known=True),
        paid_no_parental=month_service(
            month.year, month.month, period, off | parental, known=True
        ),
        worked=month_service(
            month.year,
            month.month,
            period,
            off | parental | ordinary_sick_days(request.events),
            known=True,
        ),
        ferie_service=month_service(
            month.year,
            month.month,
            period,
            suspended | cut.ferie,
            known=known and cut.known,
        )
        if cut.ferie or not cut.known
        else None,
        permit_service=month_service(
            month.year, month.month, period, suspended | cut.permits, known=known
        )
        if cut.permits
        else None,
        week_days=5 if cut.fifths else request.full_time_week_days or 5,
        sick_twelfths=_sick_twelfths(ctx, rules),
        festivities=festivities_served(
            competence, period, unpaid.whole | suspended, days=days
        ),
        scheduled_festivities=scheduled,
        quadro=ctx.worker_category is WorkerCategory.QUADRO,
        headcount=request.employer.headcount.value,
        hired_on=None if period is None else period.started_on,
        seniority_months=seniority_months_at(request.seniority, competence),
        operaio_months=None
        if request.seniority is None
        else request.seniority.operaio_months,
        part_time_ratio=ratio,
        hours_ratio=month_ratio(request),
        vertical_week_ratio=vertical_week_ratio(request, rules),
        worked_weeks=weeks,
        weekly_absent_days=weekly_absent_days,
        full_time_week=None if week is None else week.value,
        fixed_term=isinstance(request.contract_type, FixedTerm),
        subsector=request.employer.subsector,
        qualifying_shifts=request.qualifying_shifts,
        weekly_shifts=request.weekly_shifts,
        roles=roles_with_rota(request.roles, request.rota),
        entry_pay=isinstance(request.contract_type, Permanent)
        and request.contract_type.entry_pay,
        seasonal_term=request.contract_type.seasonal_or_peak
        if isinstance(request.contract_type, FixedTerm)
        else False,
        apprentice_half=request_half(ctx.contract.ccnl, request),
        apprenticeship_over=ctx.completed_apprentice is not None,
        first_level=isinstance(request.contract_type, Apprentice)
        and request.contract_type.programme is ApprenticeshipProgramme.FIRST_LEVEL,
        patron=patron_permit_day(
            ctx.contract.ccnl.parameters.employer_options,
            request.employer,
            ctx.contract.tctx.competence,
            period,
            suspended,
        ),
    )
