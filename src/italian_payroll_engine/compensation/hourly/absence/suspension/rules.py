"""The pay the TFR counts for the days away of a worker paid by the hour.

In a suspension of art. 2110 c.c. the TFR base takes "l'equivalente della
retribuzione a cui il lavoratore avrebbe avuto diritto in caso di normale
svolgimento del rapporto di lavoro" (art. 2120 c. 3 c.c.).  A monthly pay keeps
it by itself; the hours of the days away are not among those a run pays by the
hour, so what they would have paid is added here, the whole percentages of the
CCNL in and whatever is paid in their place out.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from italian_payroll_engine.compensation.hourly.absence.rules import AbsenceTerms

__all__ = ["suspended_pay"]

_ZERO = Decimal(0)


def suspended_pay(
    terms: AbsenceTerms | None, days: Iterable[date], hours: Decimal = _ZERO
) -> Decimal:
    """Return what the days away would have added to the TFR base.

    Args:
        terms: The terms of a run paid by the hour, ``None`` for any other.
        days: The calendar days away.
        hours: Hours away on other days.

    Returns:
        The pay of the normal hours of the working days, a national holiday
        left out: the caller states its pay with the holidays of the month.
    """
    if terms is None:
        return _ZERO
    clause = terms.percentages[0][1]
    working = sum(terms.working(clause, day) for day in days)
    away = terms.daily_hours(clause) * working + hours
    return money(terms.tfr_hour * away)
