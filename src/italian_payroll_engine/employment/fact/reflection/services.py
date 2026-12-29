"""Missing averages of the variable elements the institutes of a run hold."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.employment.fact.commission.rules import commission_issues
from italian_payroll_engine.employment.fact.diaria.rules import diaria_issue
from italian_payroll_engine.employment.fact.piecework.rules import piecework_issue
from italian_payroll_engine.employment.fact.shift.months.rules import (
    shift_months_issues,
)
from italian_payroll_engine.employment.fact.shift.rules import (
    presence_average_issue,
    shift_average_issue,
)

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["reflected_issues"]


def reflected_issues(ctx: RunContext) -> tuple[CalculationIssue | None, ...]:
    """Return the notices of the diaria and piecework, the blockers of the averages.

    Returns:
        One entry per missing average of the commissions and the shifts, ``None``
        for a diaria, for piecework or for shifts that need none.
    """
    return (
        diaria_issue(ctx),
        piecework_issue(ctx),
        shift_average_issue(ctx),
        presence_average_issue(ctx),
        *shift_months_issues(ctx),
        *commission_issues(ctx),
    )
