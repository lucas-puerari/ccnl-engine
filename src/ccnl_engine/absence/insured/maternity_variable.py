"""Normally earned variable pay in the maternity employer top-up."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ccnl_engine.absence.insured.inputs import MaternityVariablePay
    from ccnl_engine.absence.insured.maternity_rules import MaternityRules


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
