"""The CCNL terms the event handlers of a run read: travel, standby, presence."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.services import insured_terms
from italian_payroll_engine.compensation.polling_duty.rules import polling_duty_terms
from italian_payroll_engine.compensation.sunday_holiday.services import sunday_holiday
from italian_payroll_engine.contribution.minimum_base.services import run_minimum_base
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.allocation.stretch.services import (
    DayTerms,
    StretchTerms,
)
from italian_payroll_engine.event.total.handlers import _EventTotals
from italian_payroll_engine.period.context.agreement.category.services import (
    with_premiums,
)
from italian_payroll_engine.period.context.agreement.services import load_contract
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.pay.reference.minimum.rules import NetPayReference
from italian_payroll_engine.sickness.services import sickness_terms
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.working_time.availability.handlers import AvailabilityTerms
from italian_payroll_engine.working_time.hourly.components.rules import (
    cash_pay,
    components,
    superminimi,
)
from italian_payroll_engine.working_time.hourly.services import hourly_terms
from italian_payroll_engine.working_time.inputs import OvertimeEvent
from italian_payroll_engine.working_time.overtime.policies import CCNLOvertimeBands
from italian_payroll_engine.working_time.presence.handlers import PresenceTerms
from italian_payroll_engine.working_time.standby.handlers import StandbyTerms
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.sickness.term.rules import SicknessTerms
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

__all__ = [
    "availability_terms",
    "event_hourly_terms",
    "event_sickness_terms",
    "presence_terms",
    "standby_terms",
    "stretch_terms",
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


def event_sickness_terms(ctx: RunContext) -> SicknessTerms:
    """Supply the ordinary worked-month comparator to the sickness pricing.

    Returns:
        The sickness terms with the minimum from the ordinary pay run absent
        the insured suspension, when it raises the contributory wage.
    """
    terms = sickness_terms(ctx)
    inps, rules = ctx.contract.year_rules.inps, terms.rules
    if (
        inps is None
        or rules is None
        or not rules.ccnl.net_worked_month
        or not any(isinstance(e, SicknessEpisode) for e in ctx.request.events)
    ):
        return terms
    ordinary = replace(ctx, request=replace(ctx.request, events=()))
    minimum = run_minimum_base(ordinary, _EventTotals(*(Decimal(0),) * 7))
    if minimum is None or minimum.minimum is None:
        return terms
    reference = NetPayReference(minimum.actual, minimum.minimum, inps.base_whole_euro)
    return replace(terms, net_reference=reference) if reference.raises_base() else terms


def stretch_terms(ctx: RunContext) -> StretchTerms | None:
    """Return the pay of the days of a month whose terms change inside it.

    Returns:
        The chains of the month with the terms of the run at the level and
        the weekly hours of a stretch; ``None`` when the terms hold the whole
        month.
    """
    chains = ctx.month_chains
    if not chains.stretches:
        return None

    def terms_of(
        position: int, chain: MonthlyPayChain, full_time: MonthlyPayChain
    ) -> DayTerms:
        held = chains.segments[position]
        request = replace(
            ctx.request, level_code=held.level_code, weekly_hours=held.weekly_hours
        )
        of_days = replace(
            ctx,
            regular_chain=chain,
            full_time_chain=full_time,
            request=request,
            contract=with_premiums(load_contract(request, ctx.repo), request, ctx.repo),
        )
        return DayTerms(
            sickness_terms(of_days),
            insured_terms(of_days),
            hourly_terms(of_days),
            CCNLOvertimeBands.of_run(of_days),
            standby_terms(of_days),
            availability_terms(of_days),
            polling_duty_terms(of_days),
            travel_terms(of_days),
        )

    return StretchTerms(chains, terms_of)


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
        ctx.request.level_code,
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
