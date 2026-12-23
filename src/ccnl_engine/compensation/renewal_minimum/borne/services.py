"""The renewal increment a run taxes at 5%, once its absences are posted."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.compensation.renewal_minimum.borne.rules import (
    borne_increment,
    with_taxed,
)
from ccnl_engine.compensation.renewal_minimum.services import (
    renewal_minimum,
    renewal_settlement,
)
from ccnl_engine.contribution.minimum_base.services import run_minimum_base
from ccnl_engine.contribution.rate.rules import resolve_rates
from ccnl_engine.extra_month.settlement.services import ExtraMonthSettlement
from ccnl_engine.pay_item.rounding.policies import contribution_base, money
from ccnl_engine.run.models import RunKind

if TYPE_CHECKING:
    from ccnl_engine.event.total.handlers import _EventTotals
    from ccnl_engine.pay_item.facade import PayItem
    from ccnl_engine.period.context.services import RunContext

__all__ = ["settled_renewal"]

_ZERO = Decimal(0)
_EXTRA = frozenset({RunKind.THIRTEENTH, RunKind.FOURTEENTH})


def settled_renewal(
    ctx: RunContext,
    totals: _EventTotals,
    absences: tuple[PayItem, ...],
    withheld: tuple[PayItem, ...],
) -> ExtraMonthSettlement:
    """Take the renewal increment the employer bears out of the ordinary base.

    The assessment of the context stays on the whole month: the slots still
    to come are projected on it, absences or not.

    Args:
        ctx: The run.
        totals: The totals of the run but for the renewal.
        absences: The items of the events of the run.
        withheld: What the run withholds of an extra month an insurer already
            paid.  A thirteenth or a fourteenth is that extra month; the run
            of a month pays it apart from its minimo, so there it takes
            nothing from the increment.

    Returns:
        The settlement of the increment inside the employer pay, never above
        the taxable of the run; empty when the regime is not assessed.
    """
    assessment = renewal_minimum(ctx)
    if assessment is None:
        return ExtraMonthSettlement()
    whole = assessment.taxed_increment
    if whole is not None:
        chain = ctx.chain
        items = absences + withheld if ctx.run_kind in _EXTRA else absences
        pay = chain.base + chain.seniority + chain.absence_total
        taxed = min(borne_increment(whole, pay, items), _taxable(ctx, totals))
        assessment = with_taxed(assessment, taxed, ctx.var_pay_rules.rinnovo)
    return renewal_settlement(ctx, assessment)


def _taxable(ctx: RunContext, totals: _EventTotals) -> Decimal:
    """Return the taxable of the run before the increment leaves it.

    Returns:
        The IRPEF base less the employee INPS on the base of the run, raised
        to its minimum; never below zero.
    """
    gross = ctx.monthly_gross
    rules = ctx.contract.year_rules
    whole_euro = rules.inps is None or rules.inps.base_whole_euro
    base = gross + totals.inps_base
    minimum = run_minimum_base(ctx, totals.inps_base)
    base = base if minimum is None else minimum.raise_to_minimum(base)
    rates = resolve_rates(rules, ctx.request.contract_type, ctx.worker_category)
    own = money(contribution_base(base, whole_euro=whole_euro) * rates.employee_rate)
    return max(gross + totals.irpef_base - own, _ZERO)
