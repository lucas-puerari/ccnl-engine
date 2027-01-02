"""Notice of the unstated allowances of the year before, paid on the ferie."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.leave.inputs import ferie_days_taken
from italian_payroll_engine.leave.prior_year.rules import ferie_allowance_clause

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["ferie_allowance_issue"]


def ferie_allowance_issue(ctx: RunContext) -> CalculationIssue | None:
    """Report ferie taken under the clause with no yearly total stated.

    Returns:
        One non-blocking notice, or ``None`` before the clause, without ferie
        in the run or with a total, zero included.
    """
    clause = ferie_allowance_clause(ctx.contract.ccnl)
    if (
        clause is None
        or ctx.contract.tctx.competence < clause.valid_from
        or ctx.request.prior_year_work_allowances is not None
        or not ferie_days_taken(ctx.request.events)
    ):
        return None
    return CalculationIssue(
        code="prior_year_work_allowances_unknown",
        capability="leave",
        message=(
            "the ferie are paid with a share of the shift, external service and "
            "working conditions allowances of the year before: state "
            "PeriodFacts.prior_year_work_allowances, zero for none; this run "
            "pays no such share"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact="prior_year_work_allowances",
        blocks=False,
    )
