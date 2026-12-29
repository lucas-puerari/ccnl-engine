"""Panificazione Assipan arts. 33 to 36: overtime with the cap of 55%.

CCNL of 2025, PDF p. 53 to 55: overtime 30%, night 50%, holiday 20%, Sunday of
bread 75%; the 75% stands alone and the others "non sono cumulabili in misura
superiore al 55%".  Night 30 + 50, held at 55; holiday 30 + 20.

Level IV, March 2026: (1,743.76 + 23.55) / 173 = 10.2157 an hour, 40.8627 for
four hours.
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

pytestmark = pytest.mark.census("panificazione-assipan")
_K = OvertimeKind
_DAY = date(2026, 3, 12)


def _paid(kind: OvertimeKind) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="panificazione-assipan",
            level_code="IV",
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(OvertimeEvent(_DAY, Decimal(4), kind=kind),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    items = [i.amount for i in result.pay_items if "_evt0" in i.item_id]
    assert items
    return sum(items, Decimal(0))


@pytest.mark.parametrize(
    ("kind", "pay"),
    [
        (_K.WEEKDAY, "53.12"),
        (_K.SUNDAY, "71.51"),
        (_K.NIGHT, "63.34"),
        (_K.HOLIDAY, "61.29"),
        (_K.REST_DAY, "71.51"),
        (_K.NIGHT_HOLIDAY, "63.34"),
        (_K.NIGHT_SUNDAY, "71.51"),
    ],
    ids=[
        "weekday",
        "sunday",
        "night",
        "holiday",
        "rest-day",
        "night-holiday",
        "night-sunday",
    ],
)
def test_overtime_by_kind_of_day(kind: OvertimeKind, pay: str) -> None:
    """Four hours of overtime by kind of day, from the table of the CCNL."""
    assert _paid(kind) == Decimal(pay)
