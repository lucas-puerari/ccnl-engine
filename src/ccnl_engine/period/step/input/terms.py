"""The CCNL terms the event handlers of a run read: travel, standby, presence."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.compensation.sunday_holiday.services import sunday_holiday
from ccnl_engine.errors import InvalidInputError
from ccnl_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from ccnl_engine.variable_pay.travel.terms import TravelTerms
from ccnl_engine.working_time.availability.handlers import AvailabilityTerms
from ccnl_engine.working_time.hourly.components import cash_pay, components, superminimi
from ccnl_engine.working_time.hourly.services import hourly_terms
from ccnl_engine.working_time.inputs import OvertimeEvent
from ccnl_engine.working_time.overtime.policies import CCNLOvertimeBands
from ccnl_engine.working_time.presence.handlers import PresenceTerms
from ccnl_engine.working_time.standby.handlers import StandbyTerms
from ccnl_engine.working_time.supplement.models import HourlyBaseMethod

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext
    from ccnl_engine.working_time.hourly.policies import HourlyTerms

__all__ = [
    "availability_terms",
    "event_hourly_terms",
    "presence_terms",
    "standby_terms",
    "travel_terms",
]


def event_hourly_terms(ctx: RunContext) -> HourlyTerms:
    """Return the hourly terms of the events of the run.

    Returns:
        The terms of the run, with whether the month pays a holiday on a
        Sunday or a day off, which leaves it no month without pay.
    """
    paid = bool(sunday_holiday(ctx).amount)
    return replace(hourly_terms(ctx), holiday_paid=paid)


def travel_terms(ctx: RunContext) -> TravelTerms:
    """Return the CCNL trasferta rules and the monthly pays a share is taken of.

    Returns:
        The terms of the run.
    """
    ccnl = ctx.contract.ccnl
    bands = CCNLOvertimeBands.of(ccnl, ctx.contract.tctx.competence.year)
    chain = ctx.regular_chain
    parts = components(chain, HourlyBaseMethod.GROSS_INCL_ALLOWANCES, ())
    return TravelTerms(
        None if ccnl.work_rules is None else ccnl.work_rules.travel_allowance,
        bands.ruleset,
        chain.base,
        sum((value for _, value in parts), Decimal(0)),
        chain.base + chain.seniority,
        ctx.worker_category,
        ctx.request.roles,
        ctx.request.employer.legacy_section_applicable,
        parts,
        ctx.request.employer.subsector,
        hourly_terms(ctx),
        tuple(e for e in ctx.request.events if isinstance(e, TravelAllowanceEvent)),
        superminimi(chain),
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
    rule = None if work is None else work.intermittent_availability
    own = None if rule is None else rule.monthly_payments
    return AvailabilityTerms(
        rule,
        bands.ruleset,
        bands.version,
        cash_pay(ctx.regular_chain),
        own or ccnl.parameters.additional_months,
    )


def presence_terms(ctx: RunContext) -> PresenceTerms:
    """Return the CCNL rule of the work in a night of presence.

    Returns:
        The terms of the run.

    Raises:
        InvalidInputError: When a worker paid for the presence has an
            ``OvertimeEvent``: such work "non saranno considerate lavoro
            straordinario" (CCNL lavoro domestico art. 11 c. 2).
    """
    ccnl = ctx.contract.ccnl
    rule = None if ccnl.work_rules is None else ccnl.work_rules.presence_work
    level = ctx.request.level_code
    if (
        rule is not None
        and level in rule.presence_levels
        and any(isinstance(e, OvertimeEvent) for e in ctx.request.events)
    ):
        msg = (
            f"level {level} is paid for a presence: the work asked for in it is "
            "not overtime, state it as a PresenceWorkEvent"
        )
        raise InvalidInputError(msg, field="PeriodFacts.events", feature="overtime")
    bands = CCNLOvertimeBands.of(ccnl, ctx.contract.tctx.competence.year)
    return PresenceTerms(rule, level, bands.ruleset, bands.version)
