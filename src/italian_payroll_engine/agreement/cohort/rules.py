"""Take the rules of the hire cohort of the worker of the run."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.cohort.issue.rules import leave_issue, unplaced
from italian_payroll_engine.compensation.cohort.rules import hire_date, with_hire_cohort
from italian_payroll_engine.compensation.legacy_section.rules import (
    with_section_elements,
)
from italian_payroll_engine.employment.apprentice.inputs import (
    Apprentice,
    ApprenticeshipProgramme,
)
from italian_payroll_engine.leave.models import LeaveEntitlementTier
from italian_payroll_engine.seniority.rules import (
    _resolve_seniority_count,
    _seniority_amount,
)
from italian_payroll_engine.severance.base.rules import with_cohort_base

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.agreement.cohort.models import HireCohort
    from italian_payroll_engine.agreement.coverage.models import CCNLWorkRules
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.leave.models import LeaveRules
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.run.types import PeriodId
    from italian_payroll_engine.seniority.models import SeniorityIncrements

__all__ = ["cohort_issue", "cohort_of", "with_cohorts"]


def _increments(
    rules: SeniorityIncrements, level_code: str, months: int, day: date
) -> Decimal:
    """Return the monthly increments ``rules`` pay a level after ``months``.

    Returns:
        The amount of the increments matured by ``months`` of service.
    """
    count = _resolve_seniority_count(rules, level_code, None, months)
    return _seniority_amount(
        rules,
        level_code,
        count,
        day,
        worker_category=None,
        is_apprentice=False,
        seniority_months=months,
    )


def _cohort_increments_better(
    own: SeniorityIncrements,
    ccnl: CCNL,
    request: PeriodCalculationRequest,
    period_id: PeriodId,
) -> bool:
    """Return whether the cohort increments pay at least the CCNL's this month.

    A cohort keeps an acquired treatment: no clause lowers it below the
    general CCNL, so the worker takes the better of the two each month
    (general criterion: worker-favourable reading).  Without the months of
    service the cohort increments apply.

    Returns:
        Whether the cohort increments are the better ones.
    """
    seniority = request.seniority
    if seniority is None:
        return True
    months = seniority.months_in_month(period_id.year, period_id.month)
    day = date(period_id.year, period_id.month, 1)
    code = request.level_code
    general = ccnl.parameters.seniority_increments
    mine = _increments(own, code, months, day)
    theirs = _increments(general, code, months, day)
    return mine >= theirs


def _holds(
    cohort: HireCohort,
    ccnl: CCNL,
    request: PeriodCalculationRequest,
    hired_on: date | None,
) -> bool | None:
    """Return whether the worker of ``request`` is in ``cohort``.

    Returns:
        :meth:`HireCohort.holds` for the stated category, else the one of the
        level.
    """
    category = request.category
    if category is None:
        levels = (lv for lv in ccnl.levels if lv.code == request.level_code)
        category = next((lv.category for lv in levels), None)
    return cohort.holds(
        hired_on,
        request.employer.subsector,
        request.work_province,
        category,
        legacy_section=request.employer.legacy_section_applicable,
    )


def cohort_of(ccnl: CCNL, request: PeriodCalculationRequest) -> HireCohort | None:
    """Return the first cohort of ``ccnl`` the worker of ``request`` is in.

    Returns:
        The cohort, ``None`` when the worker is in none or a fact the first
        possible one needs is not stated.
    """
    work = ccnl.work_rules
    if work is None:
        return None
    hired_on = hire_date(request.employment_period, request.seniority)
    for cohort in work.hire_cohorts:
        held = _holds(cohort, ccnl, request, hired_on)
        if held is not False:
            return cohort if held else None
    return None


def _annual_leave_days(
    cohort: HireCohort, request: PeriodCalculationRequest
) -> Decimal | None:
    """Return the days of ferie the worker keeps from the cohort.

    Returns:
        The days of the cohort for the stated working week, else its general
        days; ``None`` when it has none or its role (``annual_leave_role``)
        is not among those stated.
    """
    role = cohort.annual_leave_role
    if role is not None and role not in (request.roles or frozenset()):
        return None
    week_days = request.full_time_week_days
    if week_days is not None and week_days in cohort.annual_leave_days_by_week:
        return cohort.annual_leave_days_by_week[week_days]
    return cohort.annual_leave_days


def _leave(
    cohort: HireCohort, leave: LeaveRules, request: PeriodCalculationRequest
) -> LeaveRules:
    """Return the leave rules of the cohort.

    Returns:
        ``leave`` with the days of ferie of the cohort when they are more, and
        without the permits it does not accrue.
    """
    update: dict[str, object] = {}
    days = _annual_leave_days(cohort, request)
    if days is not None and days > leave.default_annual_days:
        tier = LeaveEntitlementTier(service_months_min=0, annual_days=days)
        of_roles = (
            t
            for t in leave.entitlement_tiers
            if t.role is not None and t.annual_days > days
        )
        update = {"default_annual_days": days, "entitlement_tiers": (tier, *of_roles)}
    if cohort.permits_out:
        update["permits"] = tuple(
            p for p in leave.permits if p.bucket not in cohort.permits_out
        )
    return leave.model_copy(update=update)


def _own_track(cohort: HireCohort, request: PeriodCalculationRequest) -> bool:
    """Return whether the cohort sets the periods of the worker's apprenticeship.

    Returns:
        ``True`` for a professionalising apprentice to a level its tracks cover.
    """
    if not any(
        request.level_code in t.destination_levels for t in cohort.apprenticeship
    ):
        return False
    contract = request.contract_type
    return (
        isinstance(contract, Apprentice)
        and contract.programme is ApprenticeshipProgramme.PROFESSIONALISING
    )


def with_cohorts(
    ccnl: CCNL, request: PeriodCalculationRequest, period_id: PeriodId
) -> CCNL:
    """Return ``ccnl`` with the rules of the worker's hire cohort.

    The pay elements of the employer's section are selected first
    (:func:`~italian_payroll_engine.compensation.legacy_section.rules.with_section_elements`).
    The sickness rules and days of ferie of the cohort
    (:class:`~italian_payroll_engine.agreement.cohort.models.HireCohort`) replace the
    CCNL's, the days when they are more (Logistica: 25, but 26 for a week of
    six days), without the permits it leaves out, and its increments for a
    level they price when they pay at least the CCNL's in the month (a level
    the cohort has no amount for keeps the CCNL's), its apprenticeship tracks
    for a level they cover and its list of the TFR base;
    then the base salaries of the hire cohort
    (:func:`~italian_payroll_engine.compensation.cohort.rules.with_hire_cohort`).

    Returns:
        ``ccnl`` with the rules of the cohort, or unchanged.
    """
    ccnl = with_section_elements(ccnl, request.employer.legacy_section_applicable)
    cohort = cohort_of(ccnl, request)
    work = ccnl.work_rules
    if cohort is not None and work is not None:
        update: dict[str, object] = {}
        if cohort.sickness_rules is not None:
            update["sickness_rules"] = cohort.sickness_rules
        if work.leave_rules is not None:
            update["leave_rules"] = _leave(cohort, work.leave_rules, request)
        if cohort.tfr_base is not None:
            update |= with_cohort_base(work, cohort.tfr_base)
        changed: dict[str, object] = {"work_rules": work.model_copy(update=update)}
        if _own_track(cohort, request):
            changed["apprenticeship"] = cohort.apprenticeship
        own = cohort.seniority_increments
        if (
            own is not None
            and request.level_code in own.amount_by_level
            and _cohort_increments_better(own, ccnl, request, period_id)
        ):
            changed["parameters"] = ccnl.parameters.model_copy(
                update={"seniority_increments": own}
            )
        ccnl = ccnl.model_copy(update=changed)
    return with_hire_cohort(
        ccnl, request.employment_period, request.seniority, period_id
    )


def _unpaid(
    cohort: HireCohort, work: CCNLWorkRules, request: PeriodCalculationRequest
) -> bool:
    """Return whether no amount of the run depends on ``cohort``.

    Returns:
        ``True`` for a cohort of days of ferie only, when the CCNL accrues
        no ferie, and for one of apprenticeship tracks only, when the worker
        is not an apprentice to a level they cover.
    """
    if _own_track(cohort, request):
        return False
    leave = work.leave_rules
    return (
        cohort.sickness_rules is None
        and cohort.tfr_base is None
        and not cohort.permits_out
        and cohort.seniority_increments is None
        and (
            cohort.annual_leave_days is None
            or leave is None
            or leave.ferie_accrual is None
        )
    )


def cohort_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the issue of a hire cohort the run cannot place the worker in.

    Returns:
        An incomplete issue when the first cohort of the CCNL no stated fact
        rules the worker out misses the hire date (``seniority``) or the
        province of work (``work_province``), or the worker's cohort needs
        a role not stated for its days of ferie: the run applies the rules
        of the CCNL; else ``None``, as for a cohort no amount depends on.
    """
    request = ctx.request
    ccnl = ctx.contract.ccnl
    work = ccnl.work_rules
    if work is None:
        return None
    hired_on = hire_date(request.employment_period, request.seniority)
    for cohort in work.hire_cohorts:
        held = _holds(cohort, ccnl, request, hired_on)
        if held:
            unknown = cohort.annual_leave_role is not None and request.roles is None
            return leave_issue(cohort) if unknown else None
        if held is None and not _unpaid(cohort, work, request):
            return unplaced(cohort, hired_on)
    return None
