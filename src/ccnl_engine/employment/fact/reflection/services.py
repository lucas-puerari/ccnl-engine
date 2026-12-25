"""Missing averages of the variable elements the institutes of a run hold."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.employment.fact.commission.rules import commission_issues
from ccnl_engine.employment.fact.diaria.rules import diaria_issue
from ccnl_engine.employment.fact.shift.rules import shift_average_issue

if TYPE_CHECKING:
    from ccnl_engine.decision.models import CalculationIssue
    from ccnl_engine.period.context.services import RunContext

__all__ = ["reflected_issues"]


def reflected_issues(ctx: RunContext) -> tuple[CalculationIssue | None, ...]:
    """Return the notice of the diaria, the blockers of commissions and shifts.

    Returns:
        One entry per missing average, ``None`` for a diaria or for shifts that
        need none.
    """
    return (diaria_issue(ctx), shift_average_issue(ctx), *commission_issues(ctx))
