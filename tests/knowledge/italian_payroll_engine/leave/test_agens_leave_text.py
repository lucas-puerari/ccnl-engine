"""Railway agreement of 22 May 2025, art. 30 and art. 29 point 4 (PDF pp. 78-80).

Leave of 20 working days on a week of five days and 24 on six, 25 and 29 beyond
eight years of service; four paid days for the abolished holidays.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import LeaveBucket, LeaveTakenEvent
from tests.knowledge.italian_payroll_engine.agens_cases import run

pytestmark = pytest.mark.census("trasporto-ferroviario-agens")


@pytest.mark.parametrize(
    ("hired", "week", "days"),
    [
        (date(2021, 9, 1), 5, 20),
        (date(2021, 9, 1), 6, 24),
        (date(2010, 1, 1), 5, 25),
        (date(2010, 1, 1), 6, 29),
    ],
    ids=["five-days", "six-days", "five-days-senior", "six-days-senior"],
)
def test_the_days_of_leave_of_a_year(hired: date, week: int, days: int) -> None:
    """Art. 30 point 1 (p. 79): a twelfth of the days matures each month."""
    result = run("C2", hired=hired, worker={"full_time_week_days": week})

    (ferie,) = [b for b in result.leave_balances if b.bucket is LeaveBucket.FERIE]
    assert ferie.accrued_twelfths == Decimal(days)


@pytest.mark.parametrize(
    ("hired", "twelfths"),
    [(date(2026, 9, 15), 20), (date(2026, 9, 16), 0)],
    ids=["sixteen-days", "fifteen-days"],
)
def test_a_month_counts_past_fifteen_days(hired: date, twelfths: int) -> None:
    """Art. 30 point 1 (p. 79): "considerando mese intero le frazioni superiori"."""
    result = run("C2", hired=hired)

    (ferie,) = [b for b in result.leave_balances if b.bucket is LeaveBucket.FERIE]
    assert ferie.accrued_twelfths == Decimal(twelfths)


def test_a_day_for_the_abolished_holidays_keeps_the_pay() -> None:
    """Art. 29 point 4 (p. 78): four days of 7 h 36 m, 30.4 hours a year."""
    taken = LeaveTakenEvent(
        date(2026, 9, 7), bucket=LeaveBucket.EX_FESTIVITA, quantity=Decimal("7.6")
    )

    result = run("C2", events=(taken,))

    (left,) = [b for b in result.leave_balances if b.bucket is LeaveBucket.EX_FESTIVITA]
    assert result.period_gross == Decimal("2138.62")
    assert left.accrued_twelfths == Decimal("30.4")
