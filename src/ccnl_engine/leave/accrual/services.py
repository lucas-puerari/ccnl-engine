"""The facts of a run the accrual of its month reads."""

from __future__ import annotations

from datetime import timedelta
from typing import TYPE_CHECKING

from ccnl_engine.absence.inputs import AbsenceEvent
from ccnl_engine.absence.insured.accrual.rules import unaccrued_days
from ccnl_engine.absence.insured.parental.inputs import ParentalLeaveEvent
from ccnl_engine.apprenticeship.progress.rules import request_half
from ccnl_engine.employment.apprentice.inputs import Apprentice, ApprenticeshipProgramme
from ccnl_engine.employment.full_time.rules import part_time_ratio
from ccnl_engine.employment.inputs import FixedTerm, Permanent
from ccnl_engine.extra_month.injury.rules import late_injury_days
from ccnl_engine.leave.accrual.abolished.rules import festivities_served
from ccnl_engine.leave.accrual.absence.services import month_absences
from ccnl_engine.leave.accrual.models import AccrualFacts
from ccnl_engine.leave.accrual.patron import patron_permit_day
from ccnl_engine.leave.accrual.rules import month_service
from ccnl_engine.leave.hours.services import month_ratio
from ccnl_engine.seniority.services import seniority_months_at

if TYPE_CHECKING:
    from ccnl_engine.leave.models import LeaveRules
    from ccnl_engine.period.context.services import RunContext

__all__ = ["accrual_facts"]


def accrual_facts(ctx: RunContext, rules: LeaveRules) -> AccrualFacts:
    """Return the facts the accrual of the run's month reads.

    Returns:
        The days served, the employer size, the hire date, the seniority,
        the part-time ratio, the full-time week and the patron day.  Under
        a CCNL that keeps the hours of each period the ratio is that of the
        whole month, a change inside it included.
    """
    request = ctx.request
    absences = [e for e in request.events if isinstance(e, AbsenceEvent)]
    # An extraordinary leave, a recall, an unpaid parental leave accrue no leave.
    suspended = frozenset(
        day for event in absences if event.suspends_accrual for day in event.days
    ) | unaccrued_days(request.events, ctx.contract.ccnl)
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
    # Commercio art. 193: past day 180 of an injury the permits stop too.
    late = late_injury_days(request.events, ctx.contract.ccnl, request.seniority)
    off = unpaid.whole | suspended | late
    ratio = part_time_ratio(request)
    if rules.period_hours is not None:
        ratio = month_ratio(request)
    return AccrualFacts(
        year=month.year,
        month=month.month,
        service=month_service(month.year, month.month, period, suspended, known=known),
        employment=month_service(
            month.year, month.month, period, frozenset(), known=True
        ),
        unpaid_share=unpaid.share,
        parental_share=month_absences(ctx, suspended | parental).share,
        # Only the buckets with ``unpaid_days_unserved`` read the paid days.
        paid=month_service(month.year, month.month, period, off, known=True),
        paid_no_parental=month_service(
            month.year, month.month, period, off | parental, known=True
        ),
        festivities=festivities_served(competence, period, unpaid.whole | suspended),
        headcount=request.employer.headcount.value,
        hired_on=None if period is None else period.started_on,
        seniority_months=seniority_months_at(request.seniority, competence),
        part_time_ratio=ratio,
        hours_ratio=None if rules.period_hours is None else ratio,
        full_time_week=None if week is None else week.value,
        subsector=request.employer.subsector,
        qualifying_shifts=request.qualifying_shifts,
        weekly_shifts=request.weekly_shifts,
        roles=request.roles,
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
