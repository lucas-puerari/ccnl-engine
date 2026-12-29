"""Hand oracle: the Autostrade trasferta, a day with an overnight stay.

Art. 80 c. 1 lett. c: "In caso di trasferta che preveda la necessità di
pernottamento [...] 30 euro lordi giorno.  In caso di trasferta di durata
superiore alle 12 ore giorno [...] 20 euro [...] in caso di trasferte che
comportino la corresponsione dell'indennità di cui al primo capoverso,
quest'ultima assorbe la presente indennità."  Abroad (c. 11) the treatment
is agreed each time: no amount.

- overnight stay, 14 hours: 30.00 (absorbs the 20.00);
- overnight stay, 6 hours: 30.00;
- no overnight stay, 14 hours: 20.00;
- no overnight stay, 12 hours: none (more than 12 hours);
- no statement of the overnight stay: refused.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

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

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_DAY = date(2026, 3, 10)


def _run(hours: str, overnight: bool | None, *, abroad: bool = False) -> PeriodResult:
    event = TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="both",
        hours_away=Decimal(hours),
        overnight=overnight,
        abroad=abroad,
        tfr_base="none",
    )
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="autostrade-trafori",
        level_code="B1",
        opening_state=PeriodState.zero(),
        events=(event,),
    )
    return calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )


def _daily(hours: str, overnight: bool | None, *, abroad: bool = False) -> object:
    result = _run(hours, overnight, abroad=abroad)
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    return decision.inputs["daily_amount"]


@pytest.mark.census("autostrade-trafori")
@pytest.mark.parametrize(
    ("hours", "overnight", "daily"),
    [
        ("14", True, "30.00"),
        ("6", True, "30.00"),
        ("14", False, "20.00"),
        ("12", False, "0"),
    ],
    ids=["overnight", "overnight-short", "over-12h", "12h"],
)
def test_the_overnight_stay_absorbs_the_band(
    hours: str, overnight: bool, daily: str
) -> None:
    """30.00 with an overnight stay, else the band over 12 hours."""
    assert _daily(hours, overnight) == Decimal(daily)


def test_the_overnight_stay_must_be_stated() -> None:
    """Without the overnight fact the run is refused, naming it."""
    with pytest.raises(MissingRuleError, match="overnight stay"):
        _run("14", None)


def test_abroad_has_no_amount() -> None:
    """Abroad the treatment is agreed each time: no CCNL amount."""
    with pytest.raises(MissingRuleError, match="sets no amount for a trasferta abroad"):
        _run("14", True, abroad=True)
