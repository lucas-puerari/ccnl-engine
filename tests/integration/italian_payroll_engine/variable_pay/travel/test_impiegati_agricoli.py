"""Hand oracle: the trasferta of the Quadri e impiegati agricoli.

CCNL of 18 June 2024, art. 38: "in caso di trasferta al di fuori dal
territorio comunale sede di lavoro, una indennità giornaliera pari a 15,00
euro, elevata a 25,00 euro in caso di trasferta all'estero", whatever the
hours away.  Two days in Italy: 2 x 15.00 = 30.00; one abroad: 25.00; a
trasferta within the comune: none.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent

_DAY = date(2026, 3, 10)


def _gross(days: int, *, outside: bool, abroad: bool = False) -> Decimal:
    event = TravelAllowanceEvent(
        event_date=_DAY,
        days=days,
        outside_municipality=outside,
        meals_lodging="both",
        abroad=abroad,
        tfr_base="none",
    )
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(10)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="impiegati-tecnici-agricoli",
        level_code="3",
        opening_state=PeriodState.zero(),
        events=(event,),
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    daily = decision.inputs["daily_amount"]
    assert isinstance(daily, Decimal)
    return daily * days


@pytest.mark.census("impiegati-tecnici-agricoli")
@pytest.mark.parametrize(
    ("days", "outside", "abroad", "gross"),
    [
        (2, True, False, "30.00"),
        (1, True, True, "25.00"),
        (3, False, False, "0"),
    ],
    ids=["italy", "abroad", "within-the-comune"],
)
def test_the_daily_allowance_outside_the_comune(
    days: int, outside: bool, abroad: bool, gross: str
) -> None:
    """15.00 a day in Italy, 25.00 abroad, none within the comune."""
    assert _gross(days, outside=outside, abroad=abroad) == Decimal(gross)
