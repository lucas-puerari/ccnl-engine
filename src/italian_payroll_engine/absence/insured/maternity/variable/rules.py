"""The maternity employer top-up and the variable pay in its target."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.inputs import MaternityVariablePay
    from italian_payroll_engine.absence.insured.maternity.models import MaternityRules

__all__ = ["top_up", "variable_target"]


def variable_target(
    variable_pay: tuple[MaternityVariablePay, ...],
    rules: MaternityRules | None,
    units: Decimal,
    divisor: Decimal,
) -> Decimal:
    """Prorate only included monthly amounts by the fixed pay's quota units.

    Returns:
        The unrounded variable portion of the integration target.
    """
    if rules is None:
        return Decimal(0)
    included = sum(
        (
            item.monthly_amount
            for item in variable_pay
            if item.kind in rules.included_variable_kinds
        ),
        Decimal(0),
    )
    return included * units / divisor


def top_up(gap: Decimal, covered: int, days: int) -> Decimal:
    """Return the part of the month's ``gap`` the ``covered`` days take.

    Args:
        gap: What the month lacks to the CCNL target.
        covered: Days of the month the top-up covers.
        days: Days of the leave in the month.

    Returns:
        The amount to the cent, zero without covered days or without a gap.
    """
    if not covered:
        return Decimal(0)
    return money(max(gap, Decimal(0)) * Decimal(covered) / Decimal(days))
