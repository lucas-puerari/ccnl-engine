"""2014 signed CCNL art. 48 p. 46 and art. 48 bis pp. 46-47.

Wood D January 2026 minimum EUR 1,639.71: 20% of a 26th = EUR 12.61;
a long overnight assignment pays 15% of a 26th = EUR 9.46. Stone 5
minimum EUR 1,718.71: 20% of a 26th = EUR 13.22 per day.
"""

from decimal import Decimal

import pytest

from tests.mutation.ccnl_engine.variable_pay.travel.test_daily_share import _trip
from tests.mutation.ccnl_engine.variable_pay.travel.test_handlers import _run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"


def _daily(level: str, **changes: object) -> Decimal:
    result = _run(_trip(**changes), ccnl=(_ID, level))
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    value = decision.inputs["daily_amount"]
    assert isinstance(value, Decimal)
    return value


def test_wood_overnight_daily_allowance() -> None:
    """Art. 48(B): 1,639.71 / 26 x 20%, rounded to cents."""
    assert _daily("D") == Decimal("12.61")


def test_wood_long_overnight_daily_allowance() -> None:
    """Art. 48(B): after one month the 20% falls to 15%."""
    assert _daily("D", mission_over_month=True) == Decimal("9.46")


def test_wood_day_trip_worked_hours() -> None:
    """Art. 48(A): eight worked hours at 15% x 1,639.71 / 174."""
    assert _daily("D", overnight=False, worked_hours=Decimal(8)) == Decimal("11.31")


def test_stone_overnight_daily_allowance() -> None:
    """Art. 48 bis: after 24 hours, 1,718.71 / 26 x 20%."""
    assert _daily("5", mission_hours=Decimal(25)) == Decimal("13.22")
