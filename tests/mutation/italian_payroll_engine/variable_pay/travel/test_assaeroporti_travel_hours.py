"""Hand oracle: the Assaeroporti trasferta, hours of travel only.

Art. G31 c. 4: "un'indennità di trasferta commisurata al 10% della quota
oraria del minimo tabellare mensile e dell'indennità di contingenza,
moltiplicata per ciascuna ora effettivamente impiegata in viaggio al di fuori
del normale orario di lavoro"; the meals and lodging are refunded by company
rules, no diaria.  Level 4, March 2026: minimo 1,307.47, contingenza 522.19,
divisor 173 (Art. G28).

- hourly quota: 1,829.66 / 173 = 10.576069;
- 5 hours of travel: 5 x 0.10 x 10.576069 = 5.288 -> 5.29;
- no hours of travel: 0; not in the TFR (Art. G19 c. 4).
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


@pytest.mark.census("trasporto-aereo-assaeroporti")
@pytest.mark.parametrize(("travel", "amount"), [("5", "5.29"), ("0", "0")])
def test_only_the_hours_of_travel_are_paid(travel: str, amount: str) -> None:
    """10% of the hourly minimo and contingenza for each hour of travel."""
    event = TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="both",
        travel_hours=Decimal(travel),
    )
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="trasporto-aereo-assaeroporti",
        level_code="4",
        opening_state=PeriodState.zero(),
        events=(event,),
        category=WorkerCategory.IMPIEGATO,
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    assert decision.inputs["daily_amount"] == Decimal(amount)
    assert decision.inputs["tfr_base"] == "none"
