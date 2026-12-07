"""Missing sub-sector input for work premiums and the trasferta."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.decision.models import CalculationIssue, CalculationStatus
from ccnl_engine.event.facade import OvertimeEvent
from ccnl_engine.variable_pay.travel.inputs import TravelAllowanceEvent

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext

SUBSECTOR_FACT = "subsector"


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
        A provisional notice that does not block the payment when the CCNL
        pays the trasferta of some sub-sectors apart
        (``CcnlTravelAllowance.by_subsector``), the employer does not state
        its own and the run prices a trasferta from the CCNL, else ``None``.
    """
    work = ctx.contract.ccnl.work_rules
    rules = None if work is None else work.travel_allowance
    priced = any(
        isinstance(e, TravelAllowanceEvent) and e.daily_amount is None
        for e in ctx.request.events
    )
    if rules is None or not rules.by_subsector or not priced:
        return None
    if ctx.request.employer.subsector is not None:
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


def subsector_issues(ctx: RunContext) -> tuple[CalculationIssue | None, ...]:
    """Return the sub-sector issues of the run.

    Returns:
        The premium issue and the trasferta notice, ``None`` where absent.
    """
    return subsector_issue(ctx), travel_subsector_issue(ctx)
