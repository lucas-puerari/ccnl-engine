"""Hand oracles: Unionchimica art. 37, chimica-concia and the coibenti.

Level A, March 2026: minimo 1,690.69, no scatti.  Daily pay 1,690.69 / 25 =
67.6276; the indennità is 50% of it, 33.81, past 12 hours away:

- a day with an overnight stay and 3 hours of travel: 33.81, the travel
  absorbed; past the first month 33.81 x 0.70 = 23.67;
- a day without an overnight stay: the table of level A, 14.98, past the
  first month 10.59, for habitual travel 6.20;
- 10 hours away without an overnight stay and 2 hours of travel: no
  indennità, 2 x 50% x 1,690.69 / 175 = 9.66;
- a coibenti employer, 14 hours away: the diaria of 2024, 46.48.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent

_DAY = date(2026, 3, 10)


def _daily(event: TravelAllowanceEvent, subsector: str | None = None) -> object:
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="chimica-affini-pmi-unionchimica",
        level_code="A",
        opening_state=PeriodState.zero(),
        events=(event,),
        category=WorkerCategory.OPERAIO,
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    assert decision.inputs["tfr_base"] == "none"
    return decision.inputs["daily_amount"]


def _event(hours: str, *, overnight: bool, **facts: object) -> TravelAllowanceEvent:
    return TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="both",
        hours_away=Decimal(hours),
        overnight=overnight,
        **facts,  # type: ignore[arg-type]
    )


@pytest.mark.census("chimica-affini-pmi-unionchimica")
@pytest.mark.parametrize(
    ("hours", "overnight", "facts", "amount"),
    [
        ("20", True, {"travel_hours": Decimal(3)}, "33.81"),
        ("20", True, {"mission_over_month": True}, "23.67"),
        ("14", False, {}, "14.98"),
        ("14", False, {"mission_over_month": True}, "10.59"),
        ("14", False, {"habitual_travel": True}, "6.20"),
        ("10", False, {"travel_hours": Decimal(2)}, "9.66"),
    ],
    ids=[
        "overnight",
        "second-month",
        "day-trip",
        "day-trip-month",
        "habitual",
        "short",
    ],
)
def test_the_chimica_concia_trasferta(
    hours: str, overnight: bool, facts: dict[str, object], amount: str
) -> None:
    """The 50% share, the table without an overnight stay, the travel hours."""
    assert _daily(_event(hours, overnight=overnight, **facts)) == Decimal(amount)


def test_the_coibenti_diaria() -> None:
    """A coibenti employer pays the diaria of the norma particolare."""
    event = _event("14", overnight=True, travel_hours=Decimal(2))
    assert _daily(event, "coibentazione") == Decimal("46.48")
