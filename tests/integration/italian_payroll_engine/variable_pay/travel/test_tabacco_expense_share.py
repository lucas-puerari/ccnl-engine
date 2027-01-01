"""Hand oracle: the Tabacco trasferta, a share of the documented expenses.

Art. 36: "Qualora il servizio richieda il pernottamento fuori sede, il
lavoratore avrà diritto al rimborso delle spese di vitto e alloggio più il
20% delle spese documentate."  The refund is not pay; the 20% is the
allowance.

- 150.00 documented, overnight stay: 30.00;
- 87.35 documented, overnight stay: 17.47;
- no overnight stay: none;
- unstated overnight stay or expenses: refused.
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


def _run(expenses: str | None, overnight: bool | None) -> PeriodResult:
    event = TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="both",
        overnight=overnight,
        documented_expenses=None if expenses is None else Decimal(expenses),
        tfr_base="none",
    )
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="tabacco-apti",
        level_code="5",
        opening_state=PeriodState.zero(),
        events=(event,),
    )
    return calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )


def _daily(expenses: str | None, overnight: bool | None) -> object:
    result = _run(expenses, overnight)
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    return decision.inputs["daily_amount"]


@pytest.mark.census("tabacco-apti")
@pytest.mark.parametrize(
    ("expenses", "overnight", "daily"),
    [("150.00", True, "30.00"), ("87.35", True, "17.47"), ("150.00", False, "0")],
    ids=["150", "rounded", "no-night"],
)
def test_the_share_of_the_documented_expenses(
    expenses: str, overnight: bool, daily: str
) -> None:
    """20% of the documented board and lodging of a night away."""
    assert _daily(expenses, overnight) == Decimal(daily)


@pytest.mark.parametrize(
    ("expenses", "overnight", "named"),
    [("150.00", None, "overnight stay"), (None, True, "documented board")],
    ids=["overnight", "expenses"],
)
def test_the_facts_must_be_stated(
    expenses: str | None, overnight: bool | None, named: str
) -> None:
    """Without the overnight stay or the expenses the run is refused."""
    with pytest.raises(MissingRuleError, match=named):
        _run(expenses, overnight)
