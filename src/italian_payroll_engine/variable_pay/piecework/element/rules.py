"""The piecework profit a worker is paid as a monthly element.

Edilizia ANCE pays the operai by the hour and counts the profit in the
percentages of the hours, so the caller states it as an element of the worker
(:class:`~italian_payroll_engine.compensation.individual.inputs.IndividualElement`) of
the
code ``work_rules.piecework.element``, not as an event.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.variable_pay.piecework.inputs import FEATURE

if TYPE_CHECKING:
    from datetime import date
    from decimal import Decimal

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["BELOW_MINIMUM", "profit_minimum_issue", "with_contractual_profit"]

#: Code of the notice of a profit under the least one of the CCNL.
BELOW_MINIMUM = "piecework_below_minimum"


def _minimum(
    ccnl: CCNL, level: str | None, roles: frozenset[str] | None, day: date
) -> tuple[str, Decimal] | None:
    """Return the element of the profit and its least share of the minimo.

    Returns:
        ``None`` when the CCNL pays no profit as an element or sets no
        minimum for the level.
    """
    rules = None if ccnl.work_rules is None else ccnl.work_rules.piecework
    if rules is None or rules.element is None:
        return None
    series = rules.minimum_of(level, roles)
    return None if series is None else (rules.element, series.value_at(day))


def with_contractual_profit(
    chain: MonthlyPayChain,
    ccnl: CCNL,
    level: str | None,
    roles: frozenset[str] | None,
    day: date,
) -> MonthlyPayChain:
    """Return ``chain`` with the piecework profit up to the least of the CCNL.

    Edilizia ANCE art. 24 point 3 b counts the "utile minimo contrattuale di
    cottimo" for the Cassa Edile and the hardship indemnities, and the actual
    profit in other articles alone.

    Returns:
        ``chain`` itself when the CCNL has no minimum for the element.
    """
    minimum = _minimum(ccnl, level, roles, day)
    if minimum is None:
        return chain
    code, share = minimum
    return replace(
        chain,
        allowances=tuple(
            (a, min(value, chain.base * share) if a.code == code else value)
            for a, value in chain.allowances
        ),
    )


def profit_minimum_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of a stated profit under the least one.

    Returns:
        A notice that does not block, with both amounts; ``None`` when the
        profit reaches the least one or none is stated.
    """
    level, day = ctx.contract.level, ctx.contract.tctx.competence
    minimum = _minimum(ctx.contract.ccnl, level.code, ctx.request.roles, day)
    if minimum is None:
        return None
    code, share = minimum
    least = money(level.base_salary.value_at(day) * share)
    stated = [e.monthly for e in ctx.request.individual_elements if e.code == code]
    if not stated or stated[0] >= least:
        return None
    return CalculationIssue(
        code=BELOW_MINIMUM,
        capability=FEATURE,
        message=(
            f"the piecework profit {code} is {stated[0]} a month and the CCNL "
            f"guarantees {least} at full time: the run pays the amount stated; "
            "state at least the guaranteed one unless the worker missed it by "
            "their own ability or will"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        blocks=False,
    )
