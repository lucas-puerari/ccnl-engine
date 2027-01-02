"""Boundary semantics of travel allowance bands."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.working_time.travel.band.models import TravelAllowanceBand


@pytest.mark.parametrize(
    ("lower_exclusive", "upper_inclusive", "hours", "expected"),
    [
        (False, False, "2", True),
        (True, False, "2", False),
        (False, False, "8", False),
        (False, True, "8", True),
        (False, False, "5", True),
    ],
)
def test_band_boundary_flags(
    lower_exclusive: bool, upper_inclusive: bool, hours: str, expected: bool
) -> None:
    """The lower and upper flags govern inclusion of each endpoint."""
    series = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2020, 1, 1), valid_until=None, value=Decimal(10)
            ),
        )
    )
    band = TravelAllowanceBand(
        hours_from=Decimal(2),
        hours_until=Decimal(8),
        hours_from_exclusive=lower_exclusive,
        hours_until_inclusive=upper_inclusive,
        italy=series,
    )
    assert band.holds(Decimal(hours)) is expected
