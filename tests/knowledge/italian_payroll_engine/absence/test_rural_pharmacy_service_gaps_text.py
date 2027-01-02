"""Subsidized rural pharmacies, CCNL 7 September 2021, arts. 33, 43-45 and 57."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent, WorkInjuryEvent
from tests.knowledge.italian_payroll_engine.support import regular_period

_AGREEMENT = "farmacie-rurali-sussidiate-h121"
pytestmark = pytest.mark.census("farmacie-rurali-sussidiate-h121")


@pytest.mark.parametrize(
    ("last", "waiting", "insurer", "top_up"),
    [
        (9, "0.00", "0.00", "0.00"),
        (10, "50.06", "0.00", "0.00"),
        (12, "150.20", "0.00", "0.00"),
        (13, "150.20", "40.52", "9.56"),
    ],
)
def test_injury_waiting_and_advance(
    last: int, waiting: str, insurer: str, top_up: str
) -> None:
    """Level 4, art. 44: "integrato al 100%" of the normal pay.

    1502.06 / 30 a day, each element rounded: 32.54 + 17.18 + 0.34 = 50.06.

    Day 4: INAIL pays 60% of 67.53, 1502.06 / 173 x 40 / 6 x 14 / 12, advanced by
    the employer, who adds the rest of four days: 200.28 - 150.20 - 40.52 = 9.56.
    """
    result = regular_period(
        ccnl_id=_AGREEMENT,
        month=3,
        events=(WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, last)),),
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert decision.inputs["carenza"] == Decimal(waiting)
    assert decision.inputs["indemnity"] == Decimal(insurer)
    assert decision.inputs["indemnity_advanced"] == "yes"
    assert decision.inputs["integration"] == Decimal(top_up)
    assert decision.amount == Decimal(waiting) + Decimal(insurer) + Decimal(top_up)


def test_hourly_deduction() -> None:
    """Art. 57: 1502.06/173 = 8.68 for one absent hour."""
    result = regular_period(
        ccnl_id=_AGREEMENT,
        month=3,
        events=(AbsenceEvent(date(2026, 3, 10), Decimal(1)),),
    )
    assert result.unpaid_absence_deduction == Decimal("8.68")
