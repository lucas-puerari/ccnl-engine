"""The union dues of one run: the share of the base salary it withholds.

A worker who signed a delegation (``Employment.union_dues_from``) pays, on
each payment the CCNL names
(:class:`~ccnl_engine.personal_withholding.union.models.UnionDues`), its
share of the base salary.  On a monthly payslip the base is the base salary
the run pays, read at the reference date of the CCNL; on an extra
month the base is what the run pays as that extra month, up to the base
salary of a full month.  A run before the first month of the delegation,
or on a CCNL that sets no dues, withholds nothing.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.pay_item.models import BaseSalaryEarning, ExtraMonthEarning
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.personal_withholding.union.models import UnionDuesReference

if TYPE_CHECKING:
    from collections.abc import Iterable

    from ccnl_engine.pay_item.facade import PayItem
    from ccnl_engine.period.context.services import RunContext

__all__ = ["FEATURE", "union_dues_due"]

#: Capability the dues are decided and posted under.
FEATURE = "union_dues"

_ZERO = Decimal(0)


def _table(ctx: RunContext, day: date) -> Decimal:
    period = ctx.contract.level.base_salary.period_at(day)
    return _ZERO if period is None or period.value is None else Decimal(period.value)


def union_dues_due(ctx: RunContext, items: Iterable[PayItem]) -> Decimal:
    """Return the union dues the run withholds.

    Returns:
        The rate of the CCNL times the base of each payment the run makes
        that bears the dues, rounded to the cent; zero without a
        delegation in force or a rule of the CCNL.
    """
    rules = ctx.contract.ccnl.work_rules
    dues = None if rules is None else rules.union_dues
    start = ctx.request.union_dues_from
    day = ctx.contract.tctx.competence
    if (
        dues is None
        or start is None
        or (day.year, day.month) < (start.year, start.month)
    ):
        return _ZERO
    rate_period = dues.rate.period_at(day)
    if rate_period is None or rate_period.value is None:
        return _ZERO
    now = _table(ctx, day)
    on = date(day.year, 1, 1) if dues.reference is UnionDuesReference.JANUARY else day
    full = _table(ctx, on)
    base = _ZERO
    for item in items:
        if isinstance(item, BaseSalaryEarning) and now:
            base += item.amount * full / now
        elif isinstance(item, ExtraMonthEarning) and item.month_number <= dues.payments:
            base += min(item.amount, full)
    return money(Decimal(rate_period.value) * base)
