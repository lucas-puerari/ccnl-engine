"""The variable elements in the TFR of the days of art. 2120 c. 3 c.c.

In a suspension of art. 2110 c.c. (injury, sickness, pregnancy and puerperium) the
TFR base takes "l'equivalente della retribuzione a cui il lavoratore avrebbe avuto
diritto in caso di normale svolgimento del rapporto di lavoro".  The deduction of
the days leaves the fixed pay in the base and what replaces it adds nothing, so the
average commissions, the average shift premiums, the average piecework profit and the
pay share of a diaria, which no month of absence holds, are added here, and only here.
The clause looks at the cause, not at what is paid: unpaid waiting days count, and so
does the illness past the comporto while the employment goes on.  A compulsory paternity
leave is treated as the maternity: "Il trattamento economico e normativo è determinato
ai sensi dell'articolo 22, commi da 2 a 7, e dell'articolo 23" (D.Lgs. 151/2001 art. 29
c. 1); the leave of art. 24 D.Lgs. 80/2015 counts for the TFR by its own law.  An unpaid
absence, a parental leave, a recall to arms and the permits are not among those causes
and add none.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from ccnl_engine.absence.insured.services import InsuredTerms

__all__ = ["suspension_tfr"]


def suspension_tfr(
    terms: InsuredTerms | None, units: Decimal, days: Iterable[date]
) -> Decimal:
    """Return the variable elements of ``units`` away, for the TFR base.

    Args:
        terms: The facts of the run, with the monthly share of the elements.
        units: Days or hours of the daily quota deducted.
        days: The calendar days away, for the average piecework of each.

    Returns:
        The share of the month, zero for a worker without such elements.
    """
    if terms is None or terms.pay is None:
        return Decimal(0)
    pay = terms.pay
    profit = sum((pay.tfr_piecework.get(day, Decimal(0)) for day in days), Decimal(0))
    return money(pay.tfr_share * units / pay.quota.divisor + profit)
