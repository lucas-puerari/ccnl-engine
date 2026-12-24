"""Chimica-farmaceutica art. 3 D (PDF pp. 22-25): the part-time premiums.

D1 from July 2026, 20 hours of 40: 2,420.26 x 20 / 40 = 1,210.13 a month,
over 175 x 20 / 40 = 87.5, 13.83006 an hour.  Points 8 and 11: supplementary
hours and hours added or moved by an elastic clause 10%, 20% on the days of a
shorter notice than seven.  Four hours: 55.3202, and 5.53 or 11.06.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.events import OvertimeEvent, OvertimeKind
from ccnl_engine.inputs import WeeklyHours
from tests.knowledge.ccnl_engine.chimica_cases import month

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_HALF = {
    "weekly_hours": WeeklyHours(Decimal(20)),
    "full_time_weekly_hours": WeeklyHours(Decimal(40)),
}


def test_the_month_and_the_hour_of_a_part_time() -> None:
    """Half the monthly pay; an hour of absence costs a full-time hour."""
    result = month(9, employment=_HALF)

    assert result.period_gross == Decimal("1210.13")


@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        (OvertimeKind.SUPPLEMENTARY, "60.85"),
        (OvertimeKind.ELASTIC_PLACEMENT, "5.53"),
        (OvertimeKind.ELASTIC_PLACEMENT_SHORT_NOTICE, "11.06"),
        (OvertimeKind.ELASTIC_INCREASE, "60.85"),
        (OvertimeKind.ELASTIC_INCREASE_SHORT_NOTICE, "66.38"),
    ],
    ids=["supplementary", "moved", "moved-short", "added", "added-short"],
)
def test_four_hours_outside_the_agreed_ones(kind: OvertimeKind, amount: str) -> None:
    """The moved hours take the premium alone, the others the hour too."""
    event = OvertimeEvent(date(2026, 9, 9), Decimal(4), kind=kind)
    result = month(9, events=(event,), employment=_HALF)
    (paid,) = (i.amount for i in result.pay_items if i.item_id.endswith("_evt0"))

    assert paid == Decimal(amount)
