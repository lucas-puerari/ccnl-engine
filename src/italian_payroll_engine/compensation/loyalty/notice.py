"""The loyalty award of a run, with a notice when its career is not stated.

A ``career`` award (BCC art. 102: "25 anni di anzianità di servizio
complessivamente maturati nel movimento") counts the service in the
movement from ``SeniorityFact.career_months``; without it the engine counts
the service of the increments, which for a quadro of the 3rd or 4th level
runs from the nomina and can leave the award unpaid.  The run that could
owe it then says so, without blocking.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.loyalty.rules import (
    LoyaltySettlement,
    loyalty_premium,
)
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["CAREER_UNKNOWN", "career_notice", "loyalty_award"]

#: Code of the notice of an award counted without the stated career.
CAREER_UNKNOWN = "loyalty_career_unknown"


def career_notice(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of a career award counted without the career.

    Returns:
        A non-blocking issue on a regular run of an eligible level and
        category when ``SeniorityFact.career_months`` is not stated;
        ``None`` otherwise.
    """
    clause = ctx.contract.ccnl.parameters.loyalty_premium
    if clause is None or clause.service_basis != "career":
        return None
    seniority = ctx.request.seniority
    stated = seniority is not None and seniority.career_months is not None
    level = not clause.levels or ctx.request.level_code in clause.levels
    eligible = ctx.worker_category in clause.categories and level
    if stated or not eligible or ctx.run_kind is not RunKind.REGULAR:
        return None
    return CalculationIssue(
        code=CAREER_UNKNOWN,
        message=(
            "the loyalty award counts the service in the movement, which "
            "SeniorityFact.career_months does not state: the service of the "
            "increments stands for it and may pay the award late or not at all"
        ),
        status=CalculationStatus.PROVISIONAL,
        capability="bonus",
        fact="seniority",
        blocks=False,
    )


def loyalty_award(ctx: RunContext) -> LoyaltySettlement:
    """Return the loyalty award of the run, with the career notice if due.

    Returns:
        :func:`~italian_payroll_engine.compensation.loyalty.rules.loyalty_premium`,
        with :func:`career_notice` among its issues when it applies.
    """
    settlement = loyalty_premium(ctx)
    notice = career_notice(ctx)
    if notice is None:
        return settlement
    return replace(settlement, issues=(*settlement.issues, notice))
