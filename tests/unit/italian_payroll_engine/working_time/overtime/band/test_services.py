"""The record of a multiplier derived from a CCNL overtime band."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.event.facade import OvertimeEvent
from italian_payroll_engine.working_time.models import (
    OvertimeBand,
    TimeSupplementKind,
    WorkKind,
)
from italian_payroll_engine.working_time.overtime.band.services import band_decision
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.overtime.policies import (
    resolve_overtime_rate,
)

_DAY = date(2026, 3, 10)


def _inputs(premium: str, hourly_rate: Decimal | None) -> dict[str, object]:
    period = ValidityPeriod(
        valid_from=date(2020, 1, 1), valid_until=None, value=Decimal(premium)
    )
    band = OvertimeBand(
        code="OT",
        description="weekday",
        kind=TimeSupplementKind.PERCENTAGE,
        rate=TimeSeries(periods=(period,)),
        applies_to_kinds=(WorkKind.WEEKDAY,),
    )
    bands = CCNLOvertimeBands((band,))
    event = OvertimeEvent(_DAY, Decimal(2), hourly_rate)
    rate = resolve_overtime_rate(event, bands)
    decision = band_decision(event, rate, bands, Decimal(25))
    assert decision is not None
    return dict(decision.inputs)


@pytest.mark.parametrize("premium", ["0.25", "0"])
def test_the_record_shows_the_premium_of_the_band(premium: str) -> None:
    """The band supplement as read, zero included."""
    assert _inputs(premium, Decimal(10))["band_supplement"] == Decimal(premium)


@pytest.mark.parametrize(
    ("stated", "shown"), [(Decimal(10), Decimal(10)), (None, "not_stated")]
)
def test_the_record_shows_the_hourly_rate_when_stated(
    stated: Decimal | None, shown: Decimal | str
) -> None:
    """The caller's hour, or a mark that it was not given."""
    assert _inputs("0.25", stated)["hourly_rate"] == shown
