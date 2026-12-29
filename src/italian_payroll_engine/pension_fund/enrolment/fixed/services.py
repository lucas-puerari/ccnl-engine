"""The fixed employer amount of a member, in the share a run owes.

Elettrici art. 15 c. 4: the pay of a part-time worker is "riproporzionato
[...] sulla base del rapporto tra orario ridotto ed il corrispondente orario
ordinario", and the closed list of what is not leaves out the amounts of
art. 46; the thirteenth and fourteenth are paid "pro rata".
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.fund.models import EmployerFund
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["fixed_share"]

_ZERO = Decimal(0)
_ONE = Decimal(1)
_TWELVE = Decimal(12)
_PAYING_KINDS = frozenset({RunKind.REGULAR, RunKind.TERMINATION})
_EXTRA_KINDS = frozenset({RunKind.THIRTEENTH, RunKind.FOURTEENTH})


def fixed_share(ctx: RunContext, fund: EmployerFund, monthly: Decimal) -> Decimal:
    """Return the fixed amount the run owes a member of ``fund``.

    Returns:
        ``monthly`` of a fund without the proportion; otherwise its part-time
        share: whole in the run of a month, with the ratei of the extra
        months a termination settles, the ratei alone in an extra-month run
        and nothing in any other.
    """
    if not fund.enrolled_proportional or not monthly:
        return monthly
    hours, full = ctx.request.weekly_hours, ctx.request.full_time_weekly_hours
    if hours is not None and full is not None:
        monthly = money(monthly * min(hours.value / full.value, _ONE))
    if ctx.run_kind in _EXTRA_KINDS:
        months = _ZERO if ctx.accrual is None else Decimal(ctx.accrual.months)
        return money(monthly * months / _TWELVE)
    if ctx.run_kind not in _PAYING_KINDS:
        return _ZERO
    ratei = (money(monthly * Decimal(s.months) / _TWELVE) for s in ctx.settlements)
    return monthly + sum(ratei, _ZERO)
