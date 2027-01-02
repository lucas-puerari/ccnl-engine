"""ASSIV 2013 art. 100 (PDF p. 68): the trasferta beyond the jurisdiction.

"indennita di trasferta pari al 30% della quota giornaliera della normale
retribuzione mensile", times the days past 24 hours.  Level 4 in April 2026,
1,468.88 over 26 (art. 115): 16.9486 a day.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


@pytest.mark.parametrize(("days", "pay"), [(1, "16.95"), (3, "50.85")])
def test_each_day_of_mission_pays_thirty_percent(days: int, pay: str) -> None:
    """One day and three days."""
    event = TravelAllowanceEvent(
        date(2026, 4, 7),
        days=days,
        outside_municipality=True,
        meals_lodging="none",
    )
    result = commercio_run(
        event,
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )

    paid = [i.amount for i in result.pay_items if "_evt0" in i.item_id]

    assert paid == [Decimal(pay)]
