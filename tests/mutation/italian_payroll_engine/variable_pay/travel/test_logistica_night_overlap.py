"""Hand oracle: the Logistica night allowance of the travelling staff.

Art. 16: "euro 0,93 per ciascuna indennità di trasferta da 18 a 24 ore,
oppure per ogni indennità di trasferta dovuta per l'assenza coincidente,
anche in parte, con l'orario notturno".

- 20 hours away: 0.93, whatever the night;
- 10 hours away overlapping the night hours: 0.93;
- 10 hours away by day: none;
- 5 hours away (no trasferta allowance) overlapping the night: none;
- 10 hours away without the fact: refused.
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


def _night(hours: str, overlap: bool | None, level: str = "C3") -> object:
    event = TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="both",
        hours_away=Decimal(hours),
        night_overlap=overlap,
    )
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="logistica-trasporto-confetra-viaggiante",
        roles=frozenset(),
        level_code=level,
        opening_state=PeriodState.zero(),
        events=(event,),
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    return decision.inputs["night_allowance"]


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
@pytest.mark.parametrize(
    ("hours", "overlap", "night"),
    [
        ("20", None, "0.93"),
        ("10", True, "0.93"),
        ("10", False, "0"),
        ("5", True, "0"),
    ],
    ids=["18-hours", "night-overlap", "by-day", "no-trasferta"],
)
def test_the_night_allowance_on_the_night_hours(
    hours: str, overlap: bool | None, night: str
) -> None:
    """0.93 from 18 hours, or on a trasferta overlapping the night hours."""
    assert Decimal(str(_night(hours, overlap))) == Decimal(night)


def test_under_18_hours_the_overlap_must_be_stated() -> None:
    """A trasferta under 18 hours without the night fact is refused."""
    with pytest.raises(MissingRuleError, match="night_overlap"):
        _night("10", None)


def test_a_rider_has_no_night_allowance() -> None:
    """Art. 6: no trasferta, so none of the 0.93 that goes with each."""
    assert str(_night("20", None, "L116")) == "0"
