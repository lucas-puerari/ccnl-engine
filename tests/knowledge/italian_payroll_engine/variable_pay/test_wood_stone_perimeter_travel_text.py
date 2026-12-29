"""Signed 2014 CCNL art. 48 p. 46 and art. 48 bis p. 46."""

from __future__ import annotations

from decimal import Decimal

import pytest

from tests.mutation.italian_payroll_engine.variable_pay.travel.test_daily_share import (
    _trip,
)
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_handlers import _run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"


def _travel_pay(level: str, **facts: object) -> Decimal:
    """Return the earned journey pay for one day, apart from the daily premium.

    Returns:
        Journey pay in euros.
    """
    result = _run(_trip(days=1, **facts), ccnl=(_ID, level))
    return result.period_gross - (
        Decimal("1639.71") if level == "D" else Decimal("1718.71")
    )


def test_wood_commute_is_deducted_before_journey_pay() -> None:
    """Two hours out and two back less one hour of usual access: 3 x 1639.71/174."""
    assert (
        _travel_pay(
            "D", overnight=False, worked_hours=Decimal(0), travel_hours=Decimal(0)
        )
        == 0
    )
    assert _travel_pay(
        "D", overnight=False, worked_hours=Decimal(0), travel_hours=Decimal(3)
    ) == Decimal("28.27")


def test_stone_outside_shift_journey_is_full_factual_hourly_pay() -> None:
    """Two outside-shift hours at stone level 5: 2 x 1718.71 / 174."""
    assert _travel_pay("5", mission_hours=Decimal(24), travel_hours=Decimal(0)) == 0
    assert _travel_pay(
        "5", mission_hours=Decimal(24), travel_hours=Decimal(2)
    ) == Decimal("19.76")
