"""Missing months on shifts of an extra month that holds the pay of the shifts."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.variable_pay.shift_average.rules import (
    extra_month_shift_pay,
    shift_months,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["shift_months_issues"]

_NAMES = {
    RunKind.THIRTEENTH.value: "tredicesima",
    RunKind.FOURTEENTH.value: "quattordicesima",
}


def _pays(ctx: RunContext, kind: str) -> bool:
    """Return whether the run pays the extra month, or its twelfths at the end.

    Returns:
        ``True`` when some of it has matured.
    """
    own = () if ctx.accrual is None else (ctx.accrual,)
    return any(
        paid.kind.value == kind and paid.fraction > 0
        for paid in (*own, *ctx.settlements)
    )


def _issue(kind: str) -> CalculationIssue:
    fact = f"{kind}_shift_months"
    return CalculationIssue(
        code=f"{fact}_unknown",
        capability="base_salary",
        message=(
            f"the {_NAMES[kind]} holds a twelfth of the pay of the shifts for each "
            "month on shifts, and those months are not stated: the run takes every "
            f"matured month as on shifts; state PeriodFacts.{fact}"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact=fact,
        blocks=False,
    )


def shift_months_issues(ctx: RunContext) -> tuple[CalculationIssue, ...]:
    """Return the notices of the months on shifts that are not stated.

    Returns:
        A provisional notice that does not block the payment for each extra month
        the run pays to a worker whose shifts have a part in it.
    """
    request, ccnl = ctx.request, ctx.contract.ccnl
    return tuple(
        _issue(kind)
        for kind in _NAMES
        if shift_months(request, kind) is None
        and _pays(ctx, kind)
        and any(extra_month_shift_pay(ctx.ratei_chain, ccnl, request, kind))
    )
