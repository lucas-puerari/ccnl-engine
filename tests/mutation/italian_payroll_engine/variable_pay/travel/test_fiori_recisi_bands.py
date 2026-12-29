"""Hand oracle: the Fiori recisi trasferta, a share of the daily pay by hours.

Art. 39 lett. d: "pari alla percentuale della retribuzione globale (1/26)
[...] da 06 a 12 ore 20% 30%; da 13 a 24 ore 40% 50%; oltre le 24 ore 60%
70%" (Italy, abroad), on the hours of the whole mission.  Level 3, March
2026: 1,792.57 a month, no allowance.

- 8 hours: 1,792.57 x 20% / 26 = 358.514 / 26 = 13.7890 -> 13.79;
- 12 hours: still the first band -> 13.79;
- 20 hours: x 40% = 717.028 / 26 = 27.5780 -> 27.58;
- 30 hours: x 60% = 1,075.542 / 26 = 41.3670 -> 41.37;
- 8 hours abroad: x 30% = 537.771 / 26 = 20.6835 -> 20.68;
- 5 hours: none.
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


def _daily(hours: str, *, abroad: bool = False) -> object:
    event = TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="both",
        mission_hours=Decimal(hours),
        abroad=abroad,
    )
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="fiori-recisi-ancef",
        level_code="3",
        opening_state=PeriodState.zero(),
        events=(event,),
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    return decision.inputs["daily_amount"]


@pytest.mark.census("fiori-recisi-ancef")
@pytest.mark.parametrize(
    ("hours", "abroad", "daily"),
    [
        ("8", False, "13.79"),
        ("12", False, "13.79"),
        ("20", False, "27.58"),
        ("30", False, "41.37"),
        ("8", True, "20.68"),
        ("5", False, "0"),
    ],
    ids=["8h", "12h", "20h", "30h", "abroad", "5h"],
)
def test_the_share_of_the_daily_pay_by_mission_hours(
    hours: str, abroad: bool, daily: str
) -> None:
    """The band of the mission hours times the daily pay over 26."""
    assert _daily(hours, abroad=abroad) == Decimal(daily)
