"""The rate of an overtime band on a Sunday (Chimica art. 3 D 17)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.working_time.models import (
    OvertimeBand,
    TimeSupplementKind,
    WorkKind,
)
from italian_payroll_engine.working_time.overtime.band.rules import rate_on

_RATE = TimeSeries(
    periods=(
        ValidityPeriod(
            valid_from=date(2026, 1, 1), valid_until=None, value=Decimal("0.7")
        ),
    )
)


@pytest.mark.parametrize(
    ("day", "sunday", "rate"),
    [
        (date(2026, 10, 31), "1.35", "0.7"),
        (date(2026, 11, 1), "1.35", "1.35"),
        (date(2026, 11, 2), "1.35", "0.7"),
        (date(2026, 11, 1), None, "0.7"),
        (date(2025, 11, 2), "1.35", None),
    ],
    ids=["saturday", "sunday", "monday", "no-clause", "not-in-force"],
)
def test_the_rate_of_the_day(day: date, sunday: str | None, rate: str | None) -> None:
    """Another rate on a Sunday alone, none before the band."""
    band = OvertimeBand(
        code="OT",
        description="Festivo",
        kind=TimeSupplementKind.PERCENTAGE,
        rate=_RATE,
        sunday_rate=None if sunday is None else Decimal(sunday),
        applies_to_kinds=(WorkKind.HOLIDAY,),
    )
    assert rate_on(band, day) == (None if rate is None else Decimal(rate))
