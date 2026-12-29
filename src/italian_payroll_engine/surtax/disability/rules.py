"""The regional surtax of a taxpayer with a disability.

Veneto, L.R. 19/2005 art. 1 c. 5: the rate is 0.9% on the whole income up to
50,000 euro for a taxpayer with a disability, instead of the brackets.  A
worker who declares the disability (``FamilyComposition.taxpayer_disabled``)
takes it; a disabled dependent stays a provision the engine does not apply,
because the MEF ties it to the income of who has the dependent.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.surtax.table.rules import (
    has_dependent_child_or_disability,
    regional_surtax_amount,
)

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.family.inputs import FamilyComposition
    from italian_payroll_engine.surtax.table.models import RegionaleEntry

__all__ = ["regional_due"]


def regional_due(
    income: Decimal, entry: RegionaleEntry, family: FamilyComposition | None
) -> tuple[Decimal, bool]:
    """Return the regional surtax and whether no family provision is left open.

    Returns:
        ``income`` times the disability rate and ``True`` for a declared
        taxpayer disability within its income limit; else the surtax of the
        brackets, and ``True`` unless the family holds a dependent child or
        a disabled dependent, whose provisions the engine does not apply.
    """
    relief = entry.disability_rate
    if (
        relief is not None
        and family is not None
        and family.taxpayer_disabled
        and income <= relief.up_to
    ):
        return money(income * relief.rate), True
    amount = regional_surtax_amount(income, entry)
    return amount, not has_dependent_child_or_disability(family)
