"""The notices of a run that pays a home worker."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.home_work.policies import (
    EXPENSES,
    HomeWorkBasis,
)
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["EXPENSES_TAXED", "FUND_ELEMENTS", "home_work_issues"]

#: Code of the notice on the tax of the refund of the expenses.
EXPENSES_TAXED = "home_work_expenses_taxed"
#: Code of the notice on the elements in place of the funds.
FUND_ELEMENTS = "home_work_fund_elements"


def home_work_issues(ctx: RunContext) -> tuple[CalculationIssue, ...]:
    """Return the readings a run of a home worker rests on.

    Returns:
        A notice that does not block on the tax of the refund of the expenses
        and one on the elements paid in place of the funds, each when paid.
    """
    basis = ctx.proration.hourly
    if not isinstance(basis, HomeWorkBasis):
        return ()
    paid = {a.code: amount for a, amount in ctx.chain.allowances if amount}
    refund = paid.get(EXPENSES)
    elements = sum(v for code, v in paid.items() if code in basis.fund_elements)
    notices = []
    if refund:
        text = (
            f"the refund of the expenses, {refund}, is in the INPS and IRPEF "
            "bases: art. 51 c. 1 TUIR takes every sum and no rule found exempts "
            "it (L. 877/1973 art. 8 c. 3 names the refund and says nothing of the "
            f"tax); on the other reading {refund} would be out of both bases"
        )
        notices.append((EXPENSES_TAXED, text))
    if elements:
        text = (
            f"the elements owed in place of the bilateral funds, {elements}, are "
            "paid whole and in the base of the percentages for thirteenth, ferie "
            "and holidays and for the expenses: the CCNL owes them to each worker "
            f"and does not name the home workers; on the other reading {elements} "
            "and those percentages on it are not due"
        )
        notices.append((FUND_ELEMENTS, text))
    return tuple(
        CalculationIssue(
            code=code,
            capability="base_salary",
            message=message,
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.RULE,
            blocks=False,
        )
        for code, message in notices
    )
