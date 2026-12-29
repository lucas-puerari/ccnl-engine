"""Hand oracles: Chimica art. 25, the trasferta (text of 2006).

D1, March 2026, a firm with a premio (no elemento perequativo): the art. 15
punto 1 pay is minimo and IPO 2360.26.  50% of 1/25 for a day past 12
hours:

- with an overnight stay: 0.5 x 2360.26 / 25 = 47.2052 -> 47.21;
  after the first month, on the diaria of the day, 47.21 x 0.70 = 33.047
  -> 33.05; after the second, or a frequent trasferta, 47.21 x 0.40 =
  18.884 -> 18.88;
- without an overnight stay the pay counts net of 232.41: 0.5 x 2127.85 /
  25 = 42.557 -> 42.56;
- 12 hours away or fewer: nothing, unless the 12 hours are the last
  fraction of a mission over 24 hours, a day of trasferta ("superiore o
  pari a 12 ore"): 47.21.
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


def _daily(event: TravelAllowanceEvent) -> object:
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20), second_level_premium=True),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="chimica-farmaceutica-federchimica",
        level_code="D1",
        opening_state=PeriodState.zero(),
        events=(event,),
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    assert decision.inputs["tfr_base"] == "none"
    return decision.inputs["daily_amount"]


def _event(
    hours: str, *, overnight: bool | None, **facts: object
) -> TravelAllowanceEvent:
    return TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="both",
        hours_away=Decimal(hours),
        overnight=overnight,
        **facts,  # type: ignore[arg-type]
    )


@pytest.mark.parametrize(
    ("hours", "overnight", "facts", "amount"),
    [
        ("20", True, {}, "47.21"),
        ("20", True, {"mission_over_month": True}, "33.05"),
        ("20", True, {"mission_over_two_months": True}, "18.88"),
        ("20", True, {"habitual_travel": True}, "18.88"),
        ("14", False, {}, "42.56"),
        ("12", True, {"mission_hours": Decimal(12)}, "0"),
        ("11.5", True, {}, "0"),
        ("12", True, {"mission_hours": Decimal(36)}, "47.21"),
    ],
    ids=[
        "overnight",
        "month",
        "two-months",
        "frequent",
        "day-trip",
        "twelve",
        "below-twelve",
        "last-fraction",
    ],
)
def test_the_trasferta(
    hours: str, overnight: bool, facts: dict[str, object], amount: str
) -> None:
    """The 50% share, its discounts and the pay net of 232.41 without a night."""
    assert Decimal(str(_daily(_event(hours, overnight=overnight, **facts)))) == Decimal(
        amount
    )


def test_the_night_must_be_stated() -> None:
    """Without the overnight fact the pay of the share is unknown."""
    with pytest.raises(MissingRuleError, match="overnight"):
        _daily(_event("20", overnight=None))


def test_twelve_hours_need_the_mission() -> None:
    """At 12 hours the diaria depends on whether the mission exceeds 24."""
    with pytest.raises(MissingRuleError, match="whole mission"):
        _daily(_event("12", overnight=True))
