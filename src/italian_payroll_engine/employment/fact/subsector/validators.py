"""Missing sector or sub-sector: premiums, trasferta, sickness and funds."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employer.option.models import SHORT_APPLIED, SHORT_SICKNESS
from italian_payroll_engine.employment.fact.roles.validators import ROLES_FACT
from italian_payroll_engine.event.facade import OvertimeEvent
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.variable_pay.travel.agreed.rules import clause_of
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

SUBSECTOR_FACT = "subsector"
SECTOR_FACT = "inps_sector"


def sector_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the missing-fact issue of an INPS sector left open.

    Returns:
        An issue naming ``inps_sector`` for an unstated sector of a CCNL of
        several: a notice under ``inps_sector_default``; else ``None``.
    """
    sectors = ctx.contract.sector_unknown
    if not sectors:
        return None
    meta = ctx.contract.ccnl.meta
    default = meta.inps_sector_default
    return CalculationIssue(
        code="inps_sector_unknown",
        capability="inps_employer",
        message=(
            f"the employers of the CCNL are classified in {', '.join(sectors)} "
            "by the activity they carry out, and the employer does not state "
            f"its own: the amounts shown read {meta.tax_sector}"
            + (", the core activity of the CCNL" if default else "")
            + "; state EmployerProfile.inps_sector"
            + (" when the employer is classified otherwise" if default else "")
        ),
        status=CalculationStatus.PROVISIONAL
        if default
        else CalculationStatus.INCOMPLETE,
        fact=SECTOR_FACT,
        blocks=not default,
    )


def subsector_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the missing-fact issue of the sub-sector bands left out.

    Returns:
        An incomplete issue naming ``subsector`` when the CCNL sets its
        overtime bands by sub-sector, the employer does not state its own
        and the run prices an overtime event from the bands, else ``None``.
    """
    priced = any(
        isinstance(e, OvertimeEvent) and e.multiplier is None
        for e in ctx.request.events
    )
    if not (ctx.contract.subsector_unknown and priced):
        return None
    return CalculationIssue(
        code="subsector_unknown",
        capability="overtime",
        message=(
            "the CCNL sets its overtime premiums by sub-sector and the "
            "employer does not state its own: the overtime shown is priced "
            "with the first table of the CCNL; state EmployerProfile.subsector"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=SUBSECTOR_FACT,
    )


def travel_subsector_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of a trasferta priced without the employer's sub-sector.

    Returns:
        A provisional notice that does not block the payment when the run
        prices a trasferta from the CCNL and either the worker's level or
        the employer's sector agrees its diaria (:func:`_agreed_issue`) or
        the CCNL pays the trasferta of some sub-sectors apart
        (``by_subsector``) and the employer states none; else ``None``.
    """
    work = ctx.contract.ccnl.work_rules
    rules = None if work is None else work.travel_allowance
    priced = any(
        isinstance(e, TravelAllowanceEvent) and e.daily_amount is None
        for e in ctx.request.events
    )
    if rules is None or not priced:
        return None
    subsector = ctx.request.employer.subsector
    level, held = ctx.request.level_code, ctx.request.held_roles
    if clause_of(ctx.contract.ccnl, level, held) is not None:
        return _agreed_issue("the worker's level")
    if rules.others_agreed and subsector not in rules.subsectors:
        return _agreed_issue("the employer's sector")
    if not rules.by_subsector or subsector is not None:
        return None
    others = ", ".join(sorted(rules.by_subsector))
    return CalculationIssue(
        code="travel_subsector_default",
        capability="travel_allowance",
        message=(
            "the CCNL pays the trasferta of some sub-sectors apart "
            f"({others}) and the employer states none: the trasferta is priced "
            "with the general rule of the CCNL; state EmployerProfile.subsector"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact=SUBSECTOR_FACT,
        blocks=False,
    )


def sickness_subsector_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of a sickness paid without the employer's sub-sector.

    Industria turistica (arts. 183, 212, 220, 242, 248 and 288) and Turismo
    Confesercenti (arts. 236, 322, 366, 387 and 412) set one treatment for each
    section, and their general rule is the one of the hotels.

    Returns:
        A provisional notice that does not block the payment when the run pays
        a sickness, the CCNL pays the sickness of some sub-sectors apart, or
        deducts their short events apart and the employer applies it, and the
        employer states none; else ``None``.
    """
    work = ctx.contract.ccnl.work_rules
    if work is None or ctx.request.employer.subsector is not None:
        return None
    apart = sorted(
        name
        for name, rules in work.subsector_rules.items()
        if rules.sickness_rules is not None
        or (
            rules.short_absence_deductions is not None
            and ctx.request.employer.options.get(SHORT_SICKNESS) == SHORT_APPLIED
        )
    )
    sick = any(isinstance(e, SicknessEpisode) for e in ctx.request.events)
    if not apart or not sick:
        return None
    return CalculationIssue(
        code="sickness_subsector_default",
        capability="sickness",
        message=(
            "the CCNL pays the sickness of some sub-sectors apart "
            f"({', '.join(apart)}), with other amounts, and the employer states "
            "none: the sickness is paid with the general rule of the CCNL, which "
            "is wrong for those; an employer of one of them has to state it in "
            "EmployerProfile.subsector"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact=SUBSECTOR_FACT,
        blocks=False,
    )


def _agreed_issue(whose: str) -> CalculationIssue:
    """Return the notice of a diaria agreed outside the CCNL.

    Returns:
        The notice that the trasferta was paid no diaria: the CCNL leaves
        the amount of ``whose`` diaria to an agreement, company, territorial
        or individual, which the caller states as
        ``TravelAllowanceEvent.daily_amount``.
    """
    return CalculationIssue(
        code="travel_diaria_agreed",
        capability="travel_allowance",
        message=(
            f"the CCNL leaves the diaria of {whose} to an agreement: the "
            "trasferta is paid no diaria; state the agreed amount as "
            "TravelAllowanceEvent.daily_amount"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        blocks=False,
    )


def travel_role_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of a trasferta priced without the worker's roles.

    Returns:
        A provisional notice that does not block the payment when the run
        prices a trasferta from the CCNL, the CCNL pays the trasferta of
        some roles apart (``by_role``) and the roles are not stated: the
        general rule prices it; else ``None``.
    """
    work = ctx.contract.ccnl.work_rules
    rules = None if work is None else work.travel_allowance
    priced = any(
        isinstance(e, TravelAllowanceEvent) and e.daily_amount is None
        for e in ctx.request.events
    )
    if rules is None or not priced or not rules.by_role:
        return None
    if ctx.request.roles is not None:
        return None
    others = ", ".join(sorted(rules.by_role))
    return CalculationIssue(
        code="travel_role_default",
        capability="travel_allowance",
        message=(
            f"the CCNL pays the trasferta of some roles apart ({others}) and "
            "the roles of the worker are not stated: the trasferta is priced "
            "with the general rule of the CCNL; state Employment.roles (an "
            "empty set for none)"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact=ROLES_FACT,
        blocks=False,
    )


def fund_subsector_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the missing-fact issue of the funds of the employer's INPS sector.

    A CCNL that gives the firms of one INPS sector a section with funds of
    its own names them with the sub-sector of the same code (Logistica,
    Sezione quarta: ``artigianato``).  An employer that states that INPS
    sector and no sub-sector is charged the funds of the main sector.

    Returns:
        An incomplete issue naming ``subsector``; ``None`` when the
        sub-sector is stated, or no fund is of or without the sub-sector of
        the stated INPS sector.
    """
    employer = ctx.request.employer
    sector = employer.inps_sector
    if sector is None or employer.subsector is not None:
        return None
    own = [
        fund.code
        for fund in ctx.contract.ccnl.parameters.health_funds
        if sector in fund.subsectors
    ]
    if not own:
        return None
    return CalculationIssue(
        code="fund_subsector_unknown",
        capability="contractual_funds",
        message=(
            f"the CCNL gives the firms of the sub-sector {sector} funds of their "
            f"own ({', '.join(own)}) and the employer, of the INPS sector "
            f"{sector}, does not state its sub-sector: the funds shown are those "
            "of the main sector; state EmployerProfile.subsector"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=SUBSECTOR_FACT,
    )


def subsector_issues(ctx: RunContext) -> tuple[CalculationIssue | None, ...]:
    """Return the sub-sector issues of the run.

    Returns:
        Those of the premiums, trasferta, sickness and funds.
    """
    return (
        subsector_issue(ctx),
        travel_subsector_issue(ctx),
        travel_role_issue(ctx),
        sickness_subsector_issue(ctx),
        fund_subsector_issue(ctx),
    )
