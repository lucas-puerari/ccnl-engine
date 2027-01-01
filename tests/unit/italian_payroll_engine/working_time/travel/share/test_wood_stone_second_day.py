"""A second-day hourly travel share cannot be priced without a divisor."""

from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.working_time.travel.share.models import TravelDailyShare


def test_second_day_hour_rate_needs_divisor() -> None:
    """The second-day 20% without its hourly divisor is invalid."""
    with pytest.raises(ValidationError, match="second-day hourly share"):
        TravelDailyShare(
            base="pay", rate=Decimal("0.40"), second_day_hour_rate=Decimal("0.20")
        )


def test_second_day_hour_rate_with_divisor_is_valid() -> None:
    """A rate of 20% with divisor 174 is preserved exactly."""
    share = TravelDailyShare(
        base="pay",
        rate=Decimal("0.40"),
        second_day_hour_rate=Decimal("0.20"),
        day_trip_hour_divisor=Decimal(174),
        day_trip_hour_rate=Decimal("0.10"),
    )
    assert share.second_day_hour_rate == Decimal("0.20")
