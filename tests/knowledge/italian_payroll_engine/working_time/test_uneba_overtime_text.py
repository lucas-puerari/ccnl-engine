"""UNEBA art. 52: overtime at 25%, 40%, 50% and 60%.

CCNL 2023-2025, PDF p. 59: "a) diurno 25% b) notturno 40% c) festivo diurno
50% d) festivo-notturno 60%", over 164.  The Sunday with the weekly rest on
another day is not named here, as it is in art. 53 c): 25%; the other reading
takes it as festivo, 54.65.

Level 4, March 2026: 1,493.89 / 164 = 9.1091 an hour, 36.4363 for four hours.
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

pytestmark = pytest.mark.census("uneba-uneba")
_K = OvertimeKind
_DAY = date(2026, 3, 12)


def _paid(kind: OvertimeKind) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="uneba-uneba",
            level_code="4",
            category=WorkerCategory.IMPIEGATO,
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
        (_K.WEEKDAY, "45.55"),
        (_K.SUNDAY, "45.55"),
        (_K.NIGHT, "51.01"),
        (_K.HOLIDAY, "54.65"),
        (_K.NIGHT_HOLIDAY, "58.30"),
    ],
    ids=[
        "weekday",
        "sunday",
        "night",
        "holiday",
        "night-holiday",
    ],
)
def test_overtime_by_kind_of_day(kind: OvertimeKind, pay: str) -> None:
    """Four hours: 25% on a weekday and a Sunday, 40%, 50% and 60%."""
    assert _paid(kind) == Decimal(pay)
