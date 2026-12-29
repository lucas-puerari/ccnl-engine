"""Notice of an entry pay taken without the clause, where the CCNL has two."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.employment.contract.types import Permanent

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["ENTRY_CLAUSE_UNSTATED", "entry_clause_issue"]

#: Notice of an entry pay whose clause is not stated.
ENTRY_CLAUSE_UNSTATED = "entry_pay_clause_unstated"


def entry_clause_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of an entry pay two clauses of the CCNL may give.

    Returns:
        A provisional notice that does not block, naming the clause paid and
        the other one, when the hire is on the entry pay and does not state
        which; else ``None``.
    """
    contract = ctx.request.contract_type
    rule = ctx.contract.ccnl.entry_pay
    other = None if rule is None else rule.alternative
    if (
        rule is None
        or other is None
        or not isinstance(contract, Permanent)
        or not contract.entry_pay
        or contract.entry_pay_clause is not None
    ):
        return None
    return CalculationIssue(
        code=ENTRY_CLAUSE_UNSTATED,
        capability="base_salary",
        message=(
            f"the CCNL has two entry pay clauses for this worker: {rule.clause} is "
            f"paid, {other.clause} pays other shares; state "
            "Permanent.entry_pay_clause"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact="entry_pay_clause",
        blocks=False,
    )
