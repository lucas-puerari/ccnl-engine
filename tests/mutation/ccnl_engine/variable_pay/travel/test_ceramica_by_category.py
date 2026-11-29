"""Hand oracle: the Ceramica trasferta, by worker category.

Art. 42: the operai 25% of the daily retribuzione di fatto (20% after a
month away), the impiegati 15% of the daily pay of minimo and IPO, when the
absence exceeds 24 hours (a mission of two days or more); none to an
impiegato travelling as a habit.  Level E1, March 2026: 1,701.12 + IPO
79.64 = 1,780.76 a month.

- operaio: 1,780.76 x 25% / 26 = 445.19 / 26 = 17.1227 -> 17.12;
- operaio over a month: 17.12 x 0.80 = 13.696 -> 13.70;
- impiegato: 1,780.76 x 15% / 26 = 267.114 / 26 = 10.2736 -> 10.27;
- a mission of one day: none; an impiegato travelling as a habit: none.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.errors import MissingRuleError
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId
from ccnl_engine.variable_pay.travel.inputs import TravelAllowanceEvent

_DAY = date(2026, 3, 10)


def _daily(
    category: WorkerCategory | None,
    days: int = 3,
    *,
    over_month: bool = False,
    habitual: bool = False,
) -> object:
    event = TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="both",
        mission_days=days,
        mission_over_month=over_month,
        habitual_travel=habitual,
        tfr_base="none",
    )
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="ceramica-industria-confindustria",
        level_code="E1",
        category=category,
        opening_state=PeriodState.zero(),
        events=(event,),
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    return decision.inputs["daily_amount"]


@pytest.mark.parametrize(
    ("category", "days", "over_month", "habitual", "daily"),
    [
        (WorkerCategory.OPERAIO, 3, False, False, "17.12"),
        (WorkerCategory.OPERAIO, 3, True, False, "13.70"),
        (WorkerCategory.IMPIEGATO, 3, False, False, "10.27"),
        (WorkerCategory.OPERAIO, 1, False, False, "0"),
        (WorkerCategory.IMPIEGATO, 3, False, True, "0"),
    ],
    ids=["operaio", "operaio-month", "impiegato", "one-day", "habitual"],
)
def test_the_share_of_the_category(
    category: WorkerCategory, days: int, over_month: bool, habitual: bool, daily: str
) -> None:
    """The allowance of the worker's category."""
    assert _daily(category, days, over_month=over_month, habitual=habitual) == Decimal(
        daily
    )


def test_the_category_is_required() -> None:
    """Without the category the run cannot choose the allowance."""
    with pytest.raises(MissingRuleError, match="by category"):
        _daily(None)
