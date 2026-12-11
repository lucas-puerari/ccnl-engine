"""What the withholding slots still to come pay beside their pay chain.

The annual projection the deductions are set on values each upcoming slot
with the pay chain of the run (:func:`~ccnl_engine.withholding.plan.services.\
upcoming_recurring_gross`).  Two parts of a regular month are not in it:
the elementi distinti a fund owes in place of its contribution, and the
renewal increment inside the minimo taxed at 5% (L. 199/2025 art. 1 c. 7),
which AdE circ. 2/E of 24 February 2026 par. 1 keeps out of the reddito
complessivo: "non rilevano ai fini della determinazione delle detrazioni".
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.compensation.renewal_minimum.rules import INCREMENT_TAXED
from ccnl_engine.compensation.renewal_minimum.services import renewal_minimum
from ccnl_engine.fund.health.services import contractual_funds
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.run.models import RunKind

if TYPE_CHECKING:
    from ccnl_engine.period.context.services import RunContext

__all__ = ["upcoming_adjustments"]

_ZERO = Decimal(0)


def upcoming_adjustments(ctx: RunContext) -> tuple[Decimal, Decimal]:
    """Return what the slots still to come pay beside their recurring chain.

    The projection values each upcoming slot with the pay chain; two parts
    of a regular month are not in it.  The elementi distinti a fund owes in
    place of its contribution (they recur on every slot that pays them) and
    the renewal increment inside the minimo taxed at 5% (L. 199/2025 art. 1
    c. 7), which AdE circ. 2/E/2026 par. 1 keeps out of the reddito
    complessivo the deductions are set on.  Both are read on this regular
    run and carried to the upcoming slots in the ratio of their gross to a
    fully employed regular month.

    Returns:
        The elements and the taxed increment of the upcoming slots; zero
        on a run other than a regular one, or with no slot to come.
    """
    full = ctx.regular_chain.base + ctx.regular_chain.seniority
    full += ctx.regular_chain.allowances_total
    if ctx.run_kind is not RunKind.REGULAR or ctx.upcoming_gross <= 0 or full <= 0:
        return _ZERO, _ZERO
    months = ctx.upcoming_gross / full
    elements = sum(
        (
            item.amount
            for item in contractual_funds(ctx).settlement.items
            if getattr(item, "allowance_code", "").endswith("_element")
        ),
        _ZERO,
    )
    increment = _ZERO
    renewal = renewal_minimum(ctx)
    if renewal is not None and renewal.decision.reason_code == INCREMENT_TAXED:
        # A taxed decision carries the measured increment of a positive minimo.
        taxed = Decimal(str(renewal.decision.inputs["increment"]))
        increment = taxed * ctx.regular_chain.base / ctx.chain.base
    return money(months * elements), money(months * increment)
