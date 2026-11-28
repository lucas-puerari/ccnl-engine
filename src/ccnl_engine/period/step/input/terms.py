"""The CCNL terms the event handlers of a run read: travel, standby, availability."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.variable_pay.travel.terms import TravelTerms
from ccnl_engine.working_time.availability.handlers import AvailabilityTerms
from ccnl_engine.working_time.hourly.components import cash_pay
from ccnl_engine.working_time.overtime.policies import CCNLOvertimeBands
from ccnl_engine.working_time.standby.handlers import StandbyTerms

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext

__all__ = ["availability_terms", "standby_terms", "travel_terms"]


def travel_terms(ctx: RunContext) -> TravelTerms:
    """Return the CCNL trasferta rules and the monthly pays a share is taken of.

    Returns:
        The terms of the run.
    """
    ccnl = ctx.contract.ccnl
    bands = CCNLOvertimeBands.of(ccnl, ctx.contract.tctx.competence.year)
    return TravelTerms(
        None if ccnl.work_rules is None else ccnl.work_rules.travel_allowance,
        bands.ruleset,
        ctx.regular_chain.base,
        cash_pay(ctx.regular_chain),
        ctx.regular_chain.base + ctx.regular_chain.seniority,
        ctx.worker_category,
        ctx.request.employer.subsector,
    )


def standby_terms(ctx: RunContext) -> StandbyTerms:
    """Return the CCNL standby rates and the level of the worker.

    Returns:
        The terms of the run.
    """
    ccnl = ctx.contract.ccnl
    work = ccnl.work_rules
    bands = CCNLOvertimeBands.of(ccnl, ctx.contract.tctx.competence.year)
    return StandbyTerms(
        None if work is None else work.standby_rules,
        ctx.request.level_code,
        bands.ruleset,
        bands.version,
    )


def availability_terms(ctx: RunContext) -> AvailabilityTerms:
    """Return the availability rule of the CCNL and the monthly pay it takes.

    Returns:
        The terms of the run: the cash pay of the regular month (minimum,
        seniority and allowances) and the monthly payments of the CCNL.
    """
    ccnl = ctx.contract.ccnl
    work = ccnl.work_rules
    bands = CCNLOvertimeBands.of(ccnl, ctx.contract.tctx.competence.year)
    return AvailabilityTerms(
        None if work is None else work.intermittent_availability,
        bands.ruleset,
        bands.version,
        cash_pay(ctx.regular_chain),
        ccnl.parameters.additional_months,
    )
