"""What the withholding slots still to come pay beside their pay chain.

The annual projection the deductions are set on values each upcoming slot
with the pay chain of the run
(:func:`~italian_payroll_engine.withholding.plan.services.\
upcoming_recurring_gross`).  Two parts of a regular month are not in it:
the elementi distinti a fund owes in place of its contribution, and the
renewal increment inside the minimo taxed at 5% (L. 199/2025 art. 1 c. 7),
which AdE circ. 2/E of 24 February 2026 par. 1 keeps out of the reddito
complessivo: "non rilevano ai fini della determinazione delle detrazioni".
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.renewal_minimum.services import renewal_minimum
from italian_payroll_engine.fund.health.run.services import run_funds
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["upcoming_adjustments"]

_ZERO = Decimal(0)

#: Runs that read the increment of the slots still to come.
_PROJECTED = frozenset({RunKind.REGULAR, RunKind.THIRTEENTH, RunKind.FOURTEENTH})


def upcoming_adjustments(ctx: RunContext) -> tuple[Decimal, Decimal]:
    """Return what the slots still to come pay beside their recurring chain.

    The projection values each upcoming slot with the pay chain; two parts
    of a regular month are not in it.  The elementi distinti a fund owes in
    place of its contribution (they recur on every slot that pays them) and
    the renewal increment inside the minimo taxed at 5% (L. 199/2025 art. 1
    c. 7), which AdE circ. 2/E/2026 par. 1 keeps out of the reddito
    complessivo the deductions are set on.  Both are read on this run and
    carried to the upcoming slots in the ratio of their gross to a fully
    employed regular month.  A tredicesima or a quattordicesima reads the
    increment alone: left in the projection, it would lift the income of
    that run above the 20,000 EUR of the somma esente the other runs pay.

    Returns:
        The elements and the taxed increment of the upcoming slots; zero
        on an adjustment or termination run, or with no slot to come.
    """
    full = ctx.regular_chain.base + ctx.regular_chain.seniority
    full += ctx.regular_chain.allowances_total
    if ctx.run_kind not in _PROJECTED or ctx.upcoming_gross <= 0 or full <= 0:
        return _ZERO, _ZERO
    months = ctx.upcoming_gross / full
    regular = ctx.run_kind is RunKind.REGULAR
    elements = run_funds(ctx).elements if regular else _ZERO
    increment = _ZERO
    renewal = renewal_minimum(ctx)
    if renewal is not None and renewal.taxed_increment is not None:
        increment = renewal.taxed_increment * ctx.regular_chain.base / ctx.chain.base
    return money(months * elements), money(months * increment)
