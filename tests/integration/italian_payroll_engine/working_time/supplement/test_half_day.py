"""A band paid by the day, or by half of it for fewer hours (Chimica art. 21)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.event.facade import NightShiftEvent
from tests.knowledge.italian_payroll_engine.chimica_cases import month


@pytest.mark.census("chimica-farmaceutica-federchimica")
@pytest.mark.parametrize(
    ("hours", "turns", "amount"),
    [("4", "1", "133.54"), ("3.99", "0.5", "66.77")],
)
def test_the_hours_choose_the_day_or_its_half(
    hours: str, turns: str, amount: str
) -> None:
    """A1, 3,338.48 / 25, from four hours."""
    event = NightShiftEvent(event_date=date(2026, 9, 10), hours=Decimal(hours))
    result = month(9, "A1", events=(event,), employment={"roles": frozenset()})
    (decision,) = (d for d in result.decisions if d.capability == "night_work")

    assert decision.inputs["hours"] == Decimal(turns)
    assert decision.amount == Decimal(amount)
