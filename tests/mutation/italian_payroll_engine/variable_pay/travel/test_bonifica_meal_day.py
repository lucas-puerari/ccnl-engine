"""Hand oracle: the Consorzi di bonifica trasferta, by the meal taken away.

Allegato B art. 5: "Euro 1,50 per servizi prestati in trasferta entro l'arco
della mezza giornata [...]; Euro 2,00 per servizi prestati in trasferta per
tutta la giornata", the whole day when the worker takes the meal away and
goes on working.  Art. 3: a stay overnight is a missione, refunded (the
forfait is a refund, maintainer's decision): no allowance.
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


def _run(
    meals: int | None, overnight: bool | None, *, outside: bool = True
) -> PeriodResult:
    event = TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=outside,
        meals_lodging="none",
        meals=meals,
        overnight=overnight,
        tfr_base="none",
    )
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="consorzi-di-bonifica-snebi",
        level_code="D100",
        opening_state=PeriodState.zero(),
        events=(event,),
    )
    return calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )


def _daily(meals: int | None, overnight: bool | None, **kwargs: bool) -> object:
    result = _run(meals, overnight, **kwargs)
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    return decision.inputs["daily_amount"]


@pytest.mark.census("consorzi-di-bonifica-snebi")
@pytest.mark.parametrize(
    ("meals", "overnight", "outside", "daily"),
    [
        (0, False, True, "1.50"),
        (1, False, True, "2.00"),
        (2, False, True, "2.00"),
        (2, True, True, "0"),
        (1, False, False, "0"),
    ],
    ids=["half-day", "whole-day", "two-meals", "missione", "comune"],
)
def test_the_day_by_the_meal_taken_away(
    meals: int, overnight: bool, outside: bool, daily: str
) -> None:
    """1.50 without a meal away, 2.00 with one, none in missione or the comune."""
    assert _daily(meals, overnight, outside=outside) == Decimal(daily)


@pytest.mark.parametrize(
    ("meals", "overnight", "named"),
    [(1, None, "overnight stay"), (None, False, "meals taken away")],
    ids=["overnight", "meals"],
)
def test_the_facts_must_be_stated(
    meals: int | None, overnight: bool | None, named: str
) -> None:
    """Without the overnight stay or the meals the run is refused."""
    with pytest.raises(MissingRuleError, match=named):
        _run(meals, overnight)
