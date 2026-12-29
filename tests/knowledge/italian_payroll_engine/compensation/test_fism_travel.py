"""FISM art. 50: the mission allowance of the staff away with the children.

10 EUR a day for a mission over 8 and up to 24 hours, 20 EUR a day over 24
hours, read on the hours of the whole mission, the same abroad; nothing up
to 8 hours.  The article states no TFR rule: the event states it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from tests.knowledge.italian_payroll_engine.support import regular_period


@pytest.mark.census("scuole-materne-fism")
@pytest.mark.parametrize(
    ("hours", "days", "abroad", "amount"),
    [
        ("7", 1, False, "0.00"),
        ("8.5", 1, False, "10.00"),
        ("24", 1, True, "10.00"),
        ("30", 2, False, "40.00"),
        ("48", 2, True, "40.00"),
    ],
)
def test_the_daily_rate_follows_the_hours_of_the_mission(
    hours: str, days: int, *, abroad: bool, amount: str
) -> None:
    """7 hours 0; 8.5 or 24 hours 1 x 10 = 10; 30 or 48 hours 2 x 20 = 40."""
    trip = TravelAllowanceEvent(
        event_date=date(2026, 3, 10),
        days=days,
        mission_hours=Decimal(hours),
        outside_municipality=True,
        abroad=abroad,
        meals_lodging="both",
        tfr_base="none",
    )
    result = regular_period(
        ccnl_id="scuole-materne-fism", level_code="VI", month=3, events=(trip,)
    )

    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    assert decision.inputs["daily_amount"] * days == Decimal(amount)
    paid = [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]
    assert sum(paid, Decimal("0.00")) == Decimal(amount)
