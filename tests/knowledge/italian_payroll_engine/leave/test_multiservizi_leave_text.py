"""Multiservizi art. 42 (PDF p. 59): the ferie and the 40 hours of reduction.

"Pari a 22 giorni lavorativi nell'ipotesi di prestazione settimanale
distribuita su 5 giornate [...]; pari a 26 giorni [...] su 6 giornate"; "tanti
dodicesimi di ferie quanti sono i mesi interi di anzianità", a fraction of more
than fifteen days being a month.  "A partire dal 1° gennaio 1986 l'orario di
lavoro è ridotto di 40 ore annue".  A month adds a twelfth of them.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import LeaveBucket
from tests.knowledge.italian_payroll_engine.multiservizi_cases import (
    ANIP,
    COOP,
    HIRED,
    month,
)

pytestmark = [
    pytest.mark.census("multiservizi-anip"),
    pytest.mark.census("multiservizi-cooperative-confapi"),
]

_BOTH = pytest.mark.parametrize("ccnl", [ANIP, COOP], ids=["anip", "cooperative"])


def _yearly(
    ccnl: str, bucket: LeaveBucket, days: int = 5, hired: date = HIRED
) -> Decimal:
    """Return the yearly amount whose twelfth March adds to the balance.

    Returns:
        Days of ferie, hours of reduction.
    """
    result = month(ccnl, hired=hired, full_time_week_days=days)
    balances = result.closing_state.accrual.leave.balances
    return sum((b.accrued_twelfths for b in balances if b.bucket is bucket), Decimal(0))


@_BOTH
@pytest.mark.parametrize(
    ("days", "ferie"), [(5, 22), (6, 26)], ids=["five-days", "six-days"]
)
def test_the_ferie_by_days_of_the_week(ccnl: str, days: int, ferie: int) -> None:
    """Twenty-two days on five days a week, twenty-six on six."""
    assert _yearly(ccnl, LeaveBucket.FERIE, days) == ferie


@_BOTH
@pytest.mark.parametrize(
    ("hired", "ferie"),
    [(date(2026, 3, 16), 22), (date(2026, 3, 17), 0)],
    ids=["sixteen-days", "fifteen-days"],
)
def test_the_month_of_the_hire(ccnl: str, hired: date, ferie: int) -> None:
    """The month counts when more than fifteen days of it are served."""
    assert _yearly(ccnl, LeaveBucket.FERIE, hired=hired) == ferie


@_BOTH
def test_the_hours_of_reduction(ccnl: str) -> None:
    """Forty hours a year, whatever the days of the week."""
    assert _yearly(ccnl, LeaveBucket.ROL) == 40
    assert _yearly(ccnl, LeaveBucket.ROL, 6) == 40
