"""The hourly terms of a run: its CCNL, the worker's full-time chain and facts."""

from __future__ import annotations

from calendar import monthrange
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.compensation.hourly.inclusive.rules import supplement_chain
from italian_payroll_engine.compensation.presence.part_time.rules import presence_shares
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.fact.inputs import PublicEndOfService
from italian_payroll_engine.employment.full_time.rules import (
    hours_changes,
    is_vertical,
    part_time_ratio,
)
from italian_payroll_engine.types import present
from italian_payroll_engine.variable_pay.commission.window.rules import Window
from italian_payroll_engine.variable_pay.reflection.services import run_commission
from italian_payroll_engine.working_time.category.models import CategoryPremiums
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands

if TYPE_CHECKING:
    from italian_payroll_engine.employment.fact.inputs import WeeklyHours
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["hourly_terms"]


def _hours(fact: WeeklyHours | None) -> Decimal | None:
    return None if fact is None else Decimal(fact.value)


def _employed(ctx: RunContext) -> tuple[date, date]:
    """Return the employed days of the month of the run.

    Returns:
        The first and the last; the whole month without employment dates.
    """
    month, period = ctx.request.period_id, ctx.request.employment_period
    first = date(month.year, month.month, 1)
    last = first.replace(day=monthrange(month.year, month.month)[1])
    if period is None:
        return first, last
    return max(first, period.started_on), min(last, period.ended_on or last)


def hourly_terms(ctx: RunContext) -> HourlyTerms:
    """Return what the hourly base of the run's worker is derived from.

    Returns:
        The CCNL with its ruleset identity, the full-time chain and those of
        the run and of its whole month, the level, the roles, the full-time
        week, whether the employment is part time, on a stated pattern or an
        apprenticeship, the province of
        work, the premiums by category when it is not known, the employed
        days of the month, its unpaid absences, and whether the worker is under
        the TFS.
    """
    ccnl, request = ctx.contract.ccnl, ctx.request
    weekly = _hours(request.weekly_hours)
    full_time = _hours(request.full_time_weekly_hours)
    ruleset = ccnl.ruleset
    return HourlyTerms(
        ccnl=ccnl,
        chain=supplement_chain(
            ccnl,
            request.roles,
            request.level_code,
            ctx.full_time_chain,
            ctx.contract.tctx.competence,
        ),
        pay_chain=ctx.chain,
        month_chain=ctx.regular_chain,
        level_code=request.level_code,
        roles=request.roles,
        category=request.category,
        full_time_weekly_hours=full_time,
        part_time=weekly is not None and full_time is not None and weekly < full_time,
        day_share=part_time_ratio(request) or Decimal(1),
        hours_changes=hours_changes(request),
        vertical=is_vertical(request.work_pattern, request.full_time_week_days),
        pattern=request.work_pattern,
        apprentice=isinstance(request.contract_type, Apprentice),
        work_province=request.work_province,
        ruleset=f"ccnl/{ccnl.meta.ccnl_id}" if ruleset is None else ruleset.id,
        version=(
            str(ctx.contract.tctx.competence.year)
            if ruleset is None
            else ruleset.version
        ),
        by_category=_by_category(ctx),
        tfs=request.public_end_of_service is PublicEndOfService.TFS,
        commission=run_commission(ctx, Window.OVERTIME)
        / (part_time_ratio(request) or 1),
        full_time_week_days=request.full_time_week_days,
        employed=_employed(ctx),
        schedule_covered=ctx.proration.schedule_covered,
        patron_saint_day=request.employer.patron_saint_day,
        turn_hours_share=presence_shares(
            ccnl.parameters.presence_part_time_proration, request
        )[1],
        absences=tuple(
            e
            for e in request.events
            if isinstance(e, AbsenceEvent) and e.hourly_rate is None
        ),
    )


def _by_category(ctx: RunContext) -> tuple[CategoryPremiums, ...]:
    """Return the premiums of the worker in each category.

    Returns:
        One entry per CCNL of ``RunContract.by_category``: the CCNL of the
        run with the time supplements of the category, and its overtime bands
        for the level and roles; empty when no premium asks the category.
    """
    contract, request = ctx.contract, ctx.request
    year = contract.tctx.competence.year
    found: list[CategoryPremiums] = []
    for category, ccnl in contract.by_category:
        bands = CCNLOvertimeBands.of(
            ccnl, year, request.level_code, roles=request.roles
        )
        rules = present(contract.ccnl.work_rules).model_copy(
            update={"time_supplements": present(ccnl.work_rules).time_supplements}
        )
        found.append(
            CategoryPremiums(
                category,
                contract.ccnl.model_copy(update={"work_rules": rules}),
                bands.bands,
                bands.unstated_role_kinds,
            )
        )
    return tuple(found)
