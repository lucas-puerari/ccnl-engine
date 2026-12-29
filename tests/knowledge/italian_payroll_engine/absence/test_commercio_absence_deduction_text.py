"""Commercio: the deductions of an unjustified absence and of a late arrival.

2026 text.  Art. 239 (PDF p. 238): "Nel caso di assenze non giustificate sarà
operata la trattenuta di tante quote giornaliere della retribuzione di fatto
di cui all'art. 212 quante sono le giornate di assenza"; the quota
giornaliera of art. 214 divides the month by 26.  Art. 240 (PDF p. 239):
"Nei confronti dei ritardatari sarà operata una trattenuta, che dovrà
figurare sul prospetto paga, di importo pari alle spettanze corrispondenti
al ritardo"; the quota oraria of art. 215 divides it by 168 for the 40-hour
week.  Art. 242 point 4, "sospensione dalla retribuzione e dal servizio per
un massimo di giorni 10", deducts the days as art. 239 does.

Level 4, January 2026: base 1,257.46, contingenza 524.22 and third element
2.07, 1,783.75 a month; a day 1,783.75 / 26 = 68.61, an hour 1,783.75 / 168
= 10.62.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from tests.knowledge.italian_payroll_engine.support import regular_period


def _deducted(event: AbsenceEvent) -> Decimal:
    """Return the amount the ``absence`` decision of a level 4 run deducts.

    Returns:
        The deduction, positive.
    """
    result = regular_period(events=(event,))
    (decision,) = (d for d in result.decisions if d.capability == "absence")
    assert decision.amount is not None
    return -decision.amount


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(("days", "amount"), [(1, "68.61"), (10, "686.06")])
def test_an_unjustified_absence_deducts_daily_quotas(days: int, amount: str) -> None:
    """Art. 239, and a suspension of art. 242: one 26th a working day."""
    event = AbsenceEvent(
        date(2026, 1, 12),
        Decimal(8 * days),
        end_date=date(2026, 1, 11 + days + days // 6),  # Sunday 18 is not one
        working_days=days,
        no_pay_due=False,
        suspends_accrual=False,
    )
    assert _deducted(event) == Decimal(amount)


@pytest.mark.census("commercio-confcommercio")
def test_a_late_arrival_deducts_the_hourly_quota() -> None:
    """Art. 240: one hour late, 1,783.75 / 168."""
    event = AbsenceEvent(
        date(2026, 1, 13), Decimal(1), no_pay_due=False, suspends_accrual=False
    )
    assert _deducted(event) == Decimal("10.62")
