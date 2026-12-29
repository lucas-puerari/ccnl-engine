"""Laterizi art. 35 ter (renewal of 31 May 2022, p. 10): the maternity top-up.

"L'integrazione conto azienda viene erogata fino al raggiungimento del 100%
della retribuzione ordinaria."  Level C operaio, leave from 1 March to 10 August 2026:
- March: pay 2,012.08, INPS 1,801.93, top-up 210.15;
- July: 2,067.08 - 1,851.18 = 215.90;
- August: the ten days of a late birth, 8 payable days of 26, 636.02, less
  1,851.18 x 10 / 31 = 597.15: 38.87.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import MaternityLeaveEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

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
            events=(MaternityLeaveEvent(date(2026, 3, 1), date(2026, 8, 10)),),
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
    [(3, "210.15"), (7, "215.90"), (8, "38.87")],
    ids=["march", "july", "august-late-birth"],
)
def test_the_top_up_reaches_the_ordinary_pay(month: int, top_up: str) -> None:
    """100% of the ordinary gross pay for the whole leave."""
    assert _top_up(month) == Decimal(top_up)
