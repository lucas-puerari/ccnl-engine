"""2013 art. 108 p. 75: the two GPG night service rates."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import NightShiftEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


@pytest.mark.parametrize(
    ("service", "rate"),
    [("fixed_watch_count_room", "4.18"), ("road_zone_escort", "5.61")],
)
def test_night_service_pays_each_actual_night(service: str, rate: str) -> None:
    """Two nights, eight hours each: 2 x EUR 4.18 or 2 x EUR 5.61."""
    result = commercio_run(
        NightShiftEvent(date(2026, 4, 9), hours=Decimal(8), shifts=1, service=service),
        NightShiftEvent(date(2026, 4, 10), hours=Decimal(8), shifts=1, service=service),
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    event_amounts = [
        item.amount
        for item in result.pay_items
        if item.item_id.endswith(("_evt0", "_evt1"))
    ]
    assert event_amounts == [Decimal(rate), Decimal(rate)]
    assert result.period_gross == Decimal("1468.88") + 2 * Decimal(rate)
