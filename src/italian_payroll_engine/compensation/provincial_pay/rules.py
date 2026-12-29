"""Ask for the wage of the contratto provinciale where the CCNL sets a floor.

The employer states the excess of the provincial wage over the minimo of the
level as a territorial ``SecondLevelElement``, or that no provincial wage is
above it (``EmployerProfile.provincial_pay_element`` ``False``).  Without
either the run pays the national floor, below the pay of almost every worker.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.second_level.inputs import SecondLevelAgreement
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.compensation.second_level.inputs import (
        SecondLevelElement,
    )
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["OUTDATED", "UNSTATED", "provincial_wage_issue"]

#: Code of a run that pays the national floor alone.
UNSTATED = "provincial_wage_unstated"
#: Code of a run whose excess was stated before a wage or the floor moved.
OUTDATED = "provincial_wage_outdated"
_FACT = "provincial_pay_element"
_HOW = (
    "the wage a month (the wage a day times 26, the wage an hour times the hourly "
    "divisor), without the terzo elemento, less the minimo of the level, as a "
    "territorial SecondLevelElement of EmployerProfile.second_level_elements"
)


def provincial_wage_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the missing fact of the provincial wage of the level.

    Returns:
        ``None`` for a CCNL that sets the pay itself, for an employer that
        states that no provincial wage is above the minimo, and with a
        territorial element of the level in force since the last day a wage
        moved; else an incomplete issue asking for the element.
    """
    clause = ctx.contract.ccnl.parameters.provincial_pay
    employer = ctx.request.employer
    if clause is None or employer.provincial_pay_element is False:
        return None
    day = ctx.contract.tctx.competence
    stated = [
        e
        for e in employer.second_level_elements
        if e.agreement is SecondLevelAgreement.TERRITORIAL
        and e.applies_to(ctx.request.level_code, day)
    ]
    since = clause.restated_on(day)
    if not stated:
        return _issue(
            UNSTATED,
            "the CCNL leaves the pay to the contratto provinciale and sets only "
            "its floor: the amounts shown are the minimo of the level; state the "
            f"provincial wage: {_HOW}, or provincial_pay_element False when it is "
            "the minimo",
        )
    if any(e.valid_from >= since for e in stated):
        return None
    return _issue(OUTDATED, _outdated(stated, since))


def _outdated(stated: list[SecondLevelElement], since: date) -> str:
    codes = ", ".join(e.code for e in stated)
    return (
        f"the provincial wages or the minimo under them moved on {since.isoformat()} "
        f"and {codes} is in force from before: its amount is the excess over "
        f"another minimo; state from that day {_HOW}"
    )


def _issue(code: str, message: str) -> CalculationIssue:
    return CalculationIssue(
        code=code,
        capability="base_salary",
        message=message,
        status=CalculationStatus.INCOMPLETE,
        fact=_FACT,
    )
