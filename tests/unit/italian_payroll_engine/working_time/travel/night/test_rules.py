"""The night allowance paid on the night hours needs the overlap."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.travel.band.models import TravelAllowanceBand
from italian_payroll_engine.working_time.travel.models import CcnlTravelAllowance
from italian_payroll_engine.working_time.travel.night.rules import night_amount


def _series(amount: str) -> TimeSeries:
    period = ValidityPeriod(
        valid_from=date(2020, 1, 1), valid_until=None, value=Decimal(amount)
    )
    return TimeSeries(periods=(period,))


def test_an_unstated_overlap_is_a_missing_fact() -> None:
    """A trasferta of 10 hours earns it only if it touches the night."""
    rules = CcnlTravelAllowance(
        bands=(TravelAllowanceBand(hours_from=Decimal(6), italy=_series("20")),),
        night_allowance=_series("0.93"),
        night_on_overlap=True,
    )
    event = TravelAllowanceEvent(
        event_date=date(2026, 3, 10),
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        hours_away=Decimal(10),
    )

    with pytest.raises(MissingRuleError, match="state night_overlap") as raised:
        night_amount(event, rules, "ccnl-of-the-test")

    assert raised.value.as_of == date(2026, 3, 10)
    assert raised.value.feature == "travel_allowance"


@pytest.mark.parametrize(
    ("hours", "overlap", "amount"),
    [
        pytest.param("10", True, "1.86", id="short-trip-with-overlap"),
        pytest.param("10", False, "0", id="short-trip-without-overlap"),
        pytest.param("17.99", False, "0", id="just-below-threshold"),
        pytest.param("18", False, "1.86", id="at-threshold-without-overlap"),
    ],
)
def test_the_stated_overlap_decides_a_day_of_few_hours(
    *, hours: str, overlap: bool, amount: str
) -> None:
    """Logistica art. 16: two days at 0.93 each if overlapping or at least 18 hours."""
    rules = CcnlTravelAllowance(
        bands=(TravelAllowanceBand(hours_from=Decimal(6), italy=_series("20")),),
        night_allowance=_series("0.93"),
        night_on_overlap=True,
    )
    event = TravelAllowanceEvent(
        event_date=date(2026, 3, 10),
        days=2,
        outside_municipality=True,
        meals_lodging="none",
        hours_away=Decimal(hours),
        night_overlap=overlap,
    )

    assert night_amount(event, rules, "ccnl-of-the-test") == Decimal(amount)
