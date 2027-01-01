"""Lavoro domestico art. 33 c. 2: 20% of the daily minimum of Tabella A.

The minimum of the levels D and D super comprises the function allowance of
207.69 (art. 34 c. 2 a): (1404.51 + 207.69) x 20% / 26 = 12.40.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent
from tests.knowledge.italian_payroll_engine.compensation.builders import domestic_month


@pytest.mark.parametrize(
    ("level", "daily"), [("D", "12.40"), ("DS", "12.94"), ("BS", "8.10")]
)
def test_the_share_counts_the_allowance_of_the_table(level: str, daily: str) -> None:
    """1053.39 x 20% / 26 = 8.10: board and lodging stay out of the minimum."""
    trip = TravelAllowanceEvent(
        event_date=date(2026, 3, 10),
        days=1,
        outside_municipality=False,
        meals_lodging="both",
        agreed_at_hiring=False,
    )
    result = domestic_month("lavoro-domestico-convivente", level, 3, trip)
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")

    assert decision.inputs["daily_amount"] == Decimal(daily)
