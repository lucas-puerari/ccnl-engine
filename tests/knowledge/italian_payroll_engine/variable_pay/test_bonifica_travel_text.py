"""Consorzi di bonifica (SNEBI), Allegato B art. 5 (PDF p. 163).

"Euro 1,50 per servizi prestati in trasferta entro l'arco della mezza
giornata"; "Euro 2,00 per servizi prestati in trasferta per tutta la
giornata", the case of the worker who takes the meal away and goes on.
Three days of each: 4.50 and 6.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent
from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.census("consorzi-di-bonifica-snebi")
@pytest.mark.parametrize(
    ("meals", "amount"), [(0, "4.50"), (1, "6.00")], ids=["half-day", "whole-day"]
)
def test_the_day_by_the_meal_taken_away(meals: int, amount: str) -> None:
    """Three days out of the comune, back for the night."""
    trips = TravelAllowanceEvent(
        date(2026, 3, 10),
        days=3,
        outside_municipality=True,
        meals_lodging="none",
        meals=meals,
        overnight=False,
        tfr_base="none",
    )

    result = regular_period(
        ccnl_id="consorzi-di-bonifica-snebi",
        level_code="D100",
        month=3,
        events=(trips,),
    )

    paid = sum(i.amount for i in result.pay_items if "_evt0" in i.item_id)
    assert paid == Decimal(amount)
