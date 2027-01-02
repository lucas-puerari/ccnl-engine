"""Organizzazioni allevatori (AIA), art. 25 (CNEL copy, PDF pp. 27-28).

"Una indennità di € 18,00 per missioni della durata di 24 ore o frazione
proporzionale della stessa", abroad 36,00; the whole amount for a fraction
over 12 hours (b), "il 50%" over 6 and up to 12 (c), nothing up to 6 (d).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent
from tests.knowledge.italian_payroll_engine.support import regular_period

_ID = "organizzazioni-allevatori-aia"


@pytest.mark.census("organizzazioni-allevatori-aia")
@pytest.mark.parametrize(
    ("hours", "abroad", "amount"),
    [
        ("6", False, "0"),
        ("12", False, "9.00"),
        ("13", False, "18.00"),
        ("13", True, "36.00"),
    ],
    ids=["six-hours", "twelve-hours", "over-twelve", "abroad"],
)
def test_the_diaria_of_a_mission(hours: str, abroad: bool, amount: str) -> None:
    """One day away, lodging and meals refunded apart."""
    trip = TravelAllowanceEvent(
        date(2026, 3, 10),
        days=1,
        outside_municipality=True,
        meals_lodging="both",
        hours_away=Decimal(hours),
        abroad=abroad,
        tfr_base="none",
    )

    result = regular_period(ccnl_id=_ID, level_code="2/3", month=3, events=(trip,))

    paid = sum(i.amount for i in result.pay_items if "_evt0" in i.item_id)
    assert paid == Decimal(amount)
