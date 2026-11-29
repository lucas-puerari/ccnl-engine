"""Hand oracle: the forfait trasferta of the Metalmeccanica cooperative.

Testo coordinato of 16 January 2025 (CNEL 211353), Sez. Quarta, Titolo I,
art. 7 lett. B (PDF p. 43): from 1 June 2024 the whole trasferta 49.68, a
meal 12.89, the overnight stay 23.90 (from 1 June 2023: 46.47, 12.41,
21.65).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from tests.mutation.ccnl_engine.variable_pay.travel.test_handlers import _run

_LEVEL = ("metalmeccanica-cooperative", "C3")


@pytest.mark.parametrize(
    ("meals", "overnight", "daily"),
    [(2, True, "49.68"), (1, False, "12.89"), (1, True, "36.79"), (0, True, "23.90")],
)
def test_the_quotas_of_meals_and_lodging(
    meals: int, overnight: bool, daily: str
) -> None:
    """The whole trasferta, else each meal and the overnight stay."""
    event = TravelAllowanceEvent(
        event_date=date(2026, 3, 10),
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        meals=meals,
        overnight=overnight,
    )
    result = _run(event, ccnl=_LEVEL)
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    assert decision.inputs["daily_amount"] == Decimal(daily)
