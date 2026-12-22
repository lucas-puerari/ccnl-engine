"""The hourly terms of a run: its CCNL, the worker's full-time chain and facts."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.employment.apprentice.inputs import Apprentice
from ccnl_engine.working_time.hourly.policies import HourlyTerms

if TYPE_CHECKING:
    from ccnl_engine.employment.fact.inputs import WeeklyHours
    from ccnl_engine.period.context.services import RunContext

__all__ = ["hourly_terms"]


def _hours(fact: WeeklyHours | None) -> Decimal | None:
    return None if fact is None else Decimal(fact.value)


def hourly_terms(ctx: RunContext) -> HourlyTerms:
    """Return what the hourly base of the run's worker is derived from.

    Returns:
        The CCNL with its ruleset identity, the full-time chain and the
        chain of the run, the level, the roles, the full-time week, whether
        the employment is part time or an apprenticeship, and the province
        of work.
    """
    ccnl, request = ctx.contract.ccnl, ctx.request
    weekly = _hours(request.weekly_hours)
    full_time = _hours(request.full_time_weekly_hours)
    ruleset = ccnl.ruleset
    return HourlyTerms(
        ccnl=ccnl,
        chain=ctx.full_time_chain,
        pay_chain=ctx.chain,
        level_code=request.level_code,
        roles=request.roles,
        full_time_weekly_hours=full_time,
        part_time=weekly is not None and full_time is not None and weekly < full_time,
        apprentice=isinstance(request.contract_type, Apprentice),
        work_province=request.work_province,
        ruleset=f"ccnl/{ccnl.meta.ccnl_id}" if ruleset is None else ruleset.id,
        version=(
            str(ctx.contract.tctx.competence.year)
            if ruleset is None
            else ruleset.version
        ),
    )
