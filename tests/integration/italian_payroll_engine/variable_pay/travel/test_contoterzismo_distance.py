"""Hand oracle: the Contoterzismo trasferta, a daily amount by distance.

Art. 25: "fino a 15 km, euro 16,00; da 16 a 30 km, euro 28,00; da 31 a 50 km,
euro 38,00; oltre 50 km, euro 44,00", for each day of effective work.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent

_DAY = date(2026, 3, 10)


def _daily(km: str | None) -> object:
    event = TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="both",
        distance_km=None if km is None else Decimal(km),
        tfr_base="none",
    )
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(10)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="contoterzismo-caiagromec",
        level_code="1",
        opening_state=PeriodState.zero(),
        events=(event,),
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    return decision.inputs["daily_amount"]


@pytest.mark.census("contoterzismo-caiagromec")
@pytest.mark.parametrize(
    ("km", "daily"),
    [
        ("0", "16.00"),
        ("5", "16.00"),
        ("6", "16.00"),
        ("15", "16.00"),
        ("16", "28.00"),
        ("30", "28.00"),
        ("31", "38.00"),
        ("50", "38.00"),
        ("51", "44.00"),
    ],
)
def test_the_band_of_the_distance(km: str, daily: str) -> None:
    """The amount of the band the kilometres of the trip fall in."""
    assert _daily(km) == Decimal(daily)


def test_the_distance_is_required() -> None:
    """Without distance_km the event cannot be priced: no silent zero."""
    with pytest.raises(MissingRuleError, match="kilometres"):
        _daily(None)
