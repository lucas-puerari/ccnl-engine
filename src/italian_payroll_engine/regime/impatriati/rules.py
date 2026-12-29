"""The taxable income of a run under the regime of the impatriati.

Art. 5 c. 1 D.Lgs. 209/2023: the employment income "concorre alla
formazione del reddito complessivo entro il limite annuo di 600.000 euro,
nella misura del 50 per cento"; c. 3: 40% with a minor child.  The run
takes the part of its taxable income still within the yearly limit, counted
on the income of the year before the run (its gross less the employee INPS
and the deducted pension contributions), and keeps of it the taxable share;
the income above the limit is taxed in full.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.regime.impatriati.inputs import ImpatriatiRegime

__all__ = ["YEARLY_LIMIT", "impatriati_reduction", "taxable_share"]

#: Income a year the regime covers (art. 5 c. 1).
YEARLY_LIMIT = Decimal(600000)
_ZERO = Decimal(0)


def taxable_share(regime: ImpatriatiRegime) -> Decimal:
    """Return the share of the covered income that is taxable.

    Returns:
        0.40 with a minor child, else 0.50 (also when not stated).
    """
    return Decimal("0.40") if regime.minor_child else Decimal("0.50")


def impatriati_reduction(
    regime: ImpatriatiRegime | None,
    tax_year: int,
    income: Decimal,
    covered_before: Decimal,
) -> Decimal:
    """Return how much of ``income`` the regime takes out of the taxable.

    Args:
        regime: The worker's request, ``None`` without one.
        tax_year: Tax year of the payment.
        income: Taxable income of the run before the regime.
        covered_before: Income of the tax year before the run, toward the
            yearly limit.

    Returns:
        ``(1 - share)`` of the part of ``income`` within what is left of the
        yearly limit, rounded to the cent; zero without the regime, outside
        its five years, or with no income.
    """
    if regime is None or not regime.applies_in(tax_year) or income <= _ZERO:
        return _ZERO
    room = max(YEARLY_LIMIT - max(covered_before, _ZERO), _ZERO)
    covered = min(income, room)
    return money(covered * (1 - taxable_share(regime)))
