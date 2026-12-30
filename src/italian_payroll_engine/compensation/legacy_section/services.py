"""The missing facts of the pay that depends on the employer's section."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.month.services import month_without_pay
from italian_payroll_engine.compensation.change.rules import month_change
from italian_payroll_engine.compensation.cohort.rules import in_service_on
from italian_payroll_engine.compensation.legacy_section.rules import (
    with_section_elements,
)
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.event.facade import (
    AbsenceEvent,
    DisabilityPermitEvent,
    ExtraordinaryLeaveEvent,
    GenderViolenceLeaveEvent,
    MaternityLeaveEvent,
    MilitaryRecallEvent,
    ParentalLeaveEvent,
    PaternityLeaveEvent,
    PollingDutyEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.working_time.hourly.services import hourly_terms

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["section_element_issue", "section_issues", "section_quota_issue"]

_FACT = "legacy_section_applicable"
#: Events the run deducts or pays at the daily quota of the CCNL.
_BY_THE_DAY = (
    AbsenceEvent,
    DisabilityPermitEvent,
    ExtraordinaryLeaveEvent,
    GenderViolenceLeaveEvent,
    MaternityLeaveEvent,
    MilitaryRecallEvent,
    ParentalLeaveEvent,
    PaternityLeaveEvent,
    PollingDutyEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)


def section_element_issue(ctx: RunContext) -> CalculationIssue | None:
    """Name the unstated section when the run pays an element by section.

    Returns:
        An incomplete issue naming the elements paid at the amount of the
        section in force; ``None`` when the employer states its section or
        no element of the worker depends on it.
    """
    if ctx.request.employer.legacy_section_applicable is not None:
        return None
    elements = [a.code for a, _ in ctx.chain.allowances if a.legacy_section is False]
    cohort = ctx.contract.ccnl.parameters.seniority_increments.in_service_cohort
    if (
        cohort is not None
        and cohort.legacy_section is False
        and ctx.chain.seniority
        and in_service_on(ctx.request.employment_period, cohort.in_service_on)
    ):
        elements.append("the maximum of the seniority increments")
    if not elements:
        return None
    return CalculationIssue(
        code="missing_fact",
        capability="base_salary",
        message=(
            f"the CCNL sets {', '.join(elements)} by the section of the "
            f"employer (EmployerProfile.{_FACT}), which is not stated: the run "
            "pays the section in force, not the legacy one"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=_FACT,
        cause=IssueCause.FACT,
    )


def _uses_quota(ctx: RunContext) -> bool:
    """Whether the run divides the month by the days of the CCNL.

    Returns:
        True for a prorated month or one with a change of level or hours,
        and for an event paid or deducted by the day.  An absence at the rate
        of the caller, and a month without pay for a firm of either section,
        divide nothing.
    """
    request, ccnl = ctx.request, ctx.contract.ccnl
    if (
        (ctx.proration.span is not None and not ctx.proration.schedule_covered)
        or request.month_segments
        or month_change(request, ccnl, ctx.run_kind) is not None
    ):
        return True
    events = tuple(
        event
        for event in request.events
        if isinstance(event, _BY_THE_DAY)
        and not (isinstance(event, AbsenceEvent) and event.hourly_rate is not None)
    )
    legacy = replace(hourly_terms(ctx), ccnl=with_section_elements(ccnl, legacy=True))
    return bool(events) and not month_without_pay(events, legacy)


def section_quota_issue(ctx: RunContext) -> CalculationIssue | None:
    """Name the unstated section when the run divides the month by its days.

    Returns:
        An incomplete issue with the two divisors; ``None`` when the employer
        states its section, both sections divide alike or nothing in the run
        is paid or deducted by the day.
    """
    work = ctx.contract.ccnl.work_rules
    if (
        ctx.request.employer.legacy_section_applicable is not None
        or work is None
        or work.absence_rules is None
        or work.legacy_section_absence_rules is None
    ):
        return None
    used = work.absence_rules.daily_divisor_method
    legacy = work.legacy_section_absence_rules.daily_divisor_method
    if used is legacy or not _uses_quota(ctx):
        return None
    return CalculationIssue(
        code="missing_fact",
        capability="absence",
        message=(
            "the CCNL sets the pay of a day by the section of the employer "
            f"(EmployerProfile.{_FACT}), which is not stated: the run divides "
            f"the month {used.value}, the section in force, not {legacy.value}, "
            "the legacy one"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=_FACT,
        cause=IssueCause.FACT,
    )


def section_issues(ctx: RunContext) -> tuple[CalculationIssue | None, ...]:
    """Return the missing facts of a run paid by an unstated section.

    Returns:
        That of the pay elements and that of the daily quota, ``None`` for
        the one not raised.
    """
    return section_element_issue(ctx), section_quota_issue(ctx)
