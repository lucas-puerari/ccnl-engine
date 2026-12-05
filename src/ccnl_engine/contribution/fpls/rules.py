"""IVS base and solidarity of an FPLS worker above the massimali."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.contribution.results import ContributionComponent
from ccnl_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from ccnl_engine.contribution.fpls.models import FplsRules

__all__ = ["fpls_ivs_base", "solidarity"]

_ZERO = Decimal(0)


def fpls_ivs_base(
    base: Decimal, ivs_base: Decimal, *, ceiling_applies: bool, rules: FplsRules
) -> Decimal:
    """Return the IVS base of an FPLS worker for the period.

    A worker under the yearly massimale keeps ``ivs_base``; one enrolled by
    1995 takes the daily massimale of the band of its daily pay
    (``base`` over :attr:`FplsRules.days_per_month`), times those days.

    Returns:
        The IVS base, never above ``base``.
    """
    if ceiling_applies:
        return ivs_base
    days = Decimal(rules.days_per_month)
    daily = base / days
    band = next((b for b in reversed(rules.daily_bands) if daily > b.above), None)
    if band is None:
        return ivs_base
    return min(base, band.massimale * days)


def solidarity(
    base: Decimal, ivs_base: Decimal, rules: FplsRules
) -> tuple[ContributionComponent, ...]:
    """Return the solidarity of the pay above the IVS base.

    Returns:
        The employee and employer components on ``base - ivs_base``; none
        when nothing is above it.
    """
    excess = base - ivs_base
    if excess <= _ZERO:
        return ()
    return tuple(
        ContributionComponent(
            name=f"fpls_solidarity_{side}",
            base=excess,
            rate=rate,
            amount=money(excess * rate),
        )
        for side, rate in (
            ("employee", rules.solidarity_employee_rate),
            ("employer", rules.solidarity_employer_rate),
        )
    )
