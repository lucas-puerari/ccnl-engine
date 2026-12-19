"""Laterizi art. 35 ter (renewal of 31 May 2022, p. 10): the maternity top-up.

"L'integrazione conto azienda viene erogata fino al raggiungimento del 100%
della retribuzione ordinaria."  Level C operaio, leave from 1 March 2026:
- March: pay 2,012.08, INPS 1,801.93, top-up 210.15;
- July: the 150 days end on 28 July, (2,067.08 - 1,851.18) x 28/31 = 195.01;
- August: nothing.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.events import MaternityLeaveEvent
from ccnl_engine.inputs import EmploymentPeriod
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.results import PeriodResult
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId

pytestmark = pytest.mark.census("laterizi-industria-f021")


def _top_up(month: int) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=month),
            payment_date=date(2026, month, 27),
            ccnl_id="laterizi-industria-f021",
            level_code="C",
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            events=(MaternityLeaveEvent(date(2026, 3, 1), date(2026, 8, 31)),),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    (decision,) = [d for d in result.decisions if d.capability == "maternity_leave"]
    integration = decision.inputs["integration"]
    assert isinstance(integration, Decimal)
    return integration


@pytest.mark.parametrize(
    ("month", "top_up"),
    [(3, "210.15"), (7, "195.01"), (8, "0")],
    ids=["march", "july-to-day-150", "august"],
)
def test_the_top_up_reaches_the_ordinary_pay(month: int, top_up: str) -> None:
    """100% of the ordinary gross pay for the 150 days of the leave."""
    assert _top_up(month) == Decimal(top_up)
