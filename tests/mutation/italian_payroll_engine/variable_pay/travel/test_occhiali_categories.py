"""Hand oracle: the Occhiali trasferta, of the impiegati only.

Testo definitivo of 10 June 2021 (CNEL 152279), art. 96 of the impiegati:
"una indennità di trasferta pari al 30% della retribuzione giornaliera
(stipendio di fatto)", not due for an absence up to 24 hours, 20% after the
first month; the operai (art. 80) and intermedi (art. 87) are refunded
their costs only.  Level 4, March 2026: 2,042.96 / 26 x 30% = 23.57 a day;
15.71 after the first month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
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


def _daily(
    category: WorkerCategory | None, hours: str = "24", *, over_month: bool = False
) -> object:
    event = TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="both",
        hours_away=Decimal(hours),
        mission_over_month=over_month,
    )
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="occhiali-occhialeria-industria",
        level_code="4",
        opening_state=PeriodState.zero(),
        events=(event,),
        category=category,
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    return decision.inputs["daily_amount"]


@pytest.mark.parametrize(
    ("category", "hours", "over_month", "daily"),
    [
        (WorkerCategory.IMPIEGATO, "24", False, "23.57"),
        (WorkerCategory.QUADRO, "24", True, "15.71"),
        (WorkerCategory.IMPIEGATO, "20", False, "0"),
        (WorkerCategory.OPERAIO, "24", False, "0"),
    ],
    ids=["impiegato", "quadro-after-a-month", "under-24-hours", "operaio"],
)
def test_the_allowance_is_of_the_impiegati_for_a_whole_day(
    category: WorkerCategory, hours: str, over_month: bool, daily: str
) -> None:
    """30% of the daily pay to the impiegati; the operai are refunded only."""
    assert _daily(category, hours, over_month=over_month) == Decimal(daily)


def test_an_unknown_category_is_rejected() -> None:
    """The allowance is of some categories: the run needs the worker's."""
    with pytest.raises(MissingRuleError, match="some categories only"):
        _daily(None)
