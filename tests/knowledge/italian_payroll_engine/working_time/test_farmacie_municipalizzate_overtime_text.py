"""Farmacie municipalizzate art. 22: overtime at 20%, 30%, then 40%, and 40%.

CCNL 2022-2024, PDF p. 21: "maggiorata del 20% se prestato nei giorni feriali e
del 30% se prestato nei giorni festivi"; between 22 and 6 "maggiorata del 40%";
"È escluso il cumulo tra le diverse maggiorazioni".  The renewal of 15 September
2026, p. 15, pays 40% on a holiday, from its signing (art. 2 c. 1).

Level 1: March 2026, 2,109.97 / 173 = 12.1964 an hour, 48.7854 for four hours;
October 2026, 2,229.97 / 173 = 12.89, 51.56.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind

pytestmark = pytest.mark.census("farmacie-municipalizzate-assofarm")
_K = OvertimeKind


def _paid(kind: OvertimeKind, month: int) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=month),
            payment_date=date(2026, month, 27),
            ccnl_id="farmacie-municipalizzate-assofarm",
            level_code="1",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(OvertimeEvent(date(2026, month, 12), Decimal(4), kind=kind),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    items = [i.amount for i in result.pay_items if "_evt0" in i.item_id]
    assert items
    return sum(items, Decimal(0))


@pytest.mark.parametrize(
    ("kind", "month", "pay"),
    [
        (_K.WEEKDAY, 3, "58.54"),
        (_K.SUNDAY, 3, "58.54"),
        (_K.NIGHT, 3, "68.30"),
        (_K.NIGHT_HOLIDAY, 3, "68.30"),
        (_K.HOLIDAY, 3, "63.42"),
        (_K.HOLIDAY, 10, "72.18"),
        (_K.NIGHT_HOLIDAY, 10, "72.18"),
    ],
    ids=[
        "weekday",
        "sunday",
        "night",
        "night-holiday",
        "holiday-before",
        "holiday-renewal",
        "night-holiday-renewal",
    ],
)
def test_overtime_by_kind_of_day(kind: OvertimeKind, month: int, pay: str) -> None:
    """The holiday rises in the renewal; its night is 40% throughout."""
    assert _paid(kind, month) == Decimal(pay)
