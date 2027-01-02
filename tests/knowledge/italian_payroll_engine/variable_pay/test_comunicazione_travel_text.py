"""Area comunicazione art. 53: the trasferta.

Signed text of 27 February 2018, PDF p. 47: 10.00 a day of undocumented
expenses for a trasferta more than 50 km from the seat and outside the
municipality, "per un massimo di 10 giornate lavorative al mese".  Six, six
and two days of March pay 6 x 10 = 60.00, then the four days left, 40.00, and
nothing.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import TravelAllowanceEvent
from tests.knowledge.italian_payroll_engine.comunicazione_cases import artisan

pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")


def _trip(day: int, days: int) -> TravelAllowanceEvent:
    return TravelAllowanceEvent(
        date(2026, 3, day),
        days,
        True,
        "none",
        distance_km=Decimal(60),
        tfr_base="none",
    )


def test_ten_days_a_month_at_most() -> None:
    """The eleventh day on is not paid."""
    result = artisan(_trip(3, 6), _trip(17, 6), _trip(25, 2))

    assert [
        i.amount
        for i in result.pay_items
        if i.item_id.startswith("2026-03-regular_evt")
    ] == [Decimal("60.00"), Decimal("40.00"), Decimal("0.00")]
