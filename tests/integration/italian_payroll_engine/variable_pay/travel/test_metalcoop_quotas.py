"""Hand oracle: the forfait trasferta of the Metalmeccanica cooperative.

Art. 7 lett. B. Whole trasferta, meal, overnight stay:
- from 1 June 2025: 50.67, 13.15, 24.38 (CCNL of 22 July 2025, p. 41);
- from 1 June 2026: 51.68, 13.40, 24.86 (verbale of 23 June 2026, p. 2).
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

pytestmark = pytest.mark.census("metalmeccanica-cooperative")

_LEVEL = ("metalmeccanica-cooperative", "C3")


@pytest.mark.parametrize(
    ("day", "meals", "overnight", "daily"),
    [
        (date(2026, 3, 10), 2, True, "50.67"),
        (date(2026, 3, 10), 1, False, "13.15"),
        (date(2026, 3, 10), 1, True, "37.53"),
        (date(2026, 3, 10), 0, True, "24.38"),
        (date(2026, 5, 29), 2, True, "50.67"),
        (date(2026, 7, 10), 2, True, "51.68"),
        (date(2026, 7, 10), 1, False, "13.40"),
        (date(2026, 7, 10), 1, True, "38.26"),
        (date(2026, 7, 10), 0, True, "24.86"),
    ],
)
def test_the_quotas_of_meals_and_lodging(
    day: date, meals: int, overnight: bool, daily: str
) -> None:
    """The whole trasferta, else each meal and the overnight stay."""
    event = TravelAllowanceEvent(
        event_date=day,
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        meals=meals,
        overnight=overnight,
    )
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=day.year, month=day.month),
            payment_date=day.replace(day=28),
            ccnl_id=_LEVEL[0],
            level_code=_LEVEL[1],
            opening_state=PeriodState.zero(),
            events=(event,),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    assert decision.inputs["daily_amount"] == Decimal(daily)
