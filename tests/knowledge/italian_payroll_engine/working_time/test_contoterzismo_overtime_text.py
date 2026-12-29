"""Contoterzismo art. 11: overtime at 29%, 40%, 50% and 60%.

CCNL of 2024, PDF p. 17: "lavoro straordinario 29%; lavoro notturno 40%; [...]
lavoro straordinario festivo 50%; lavoro notturno festivo 60%".  Art. 13: "sono
considerati giorni festivi tutte le domeniche".

Level 3, March 2026: 1,974.03 / 169 = 11.6807 an hour, 46.7226 for four hours.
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

pytestmark = pytest.mark.census("contoterzismo-caiagromec")
_K = OvertimeKind
_DAY = date(2026, 3, 12)


def _paid(kind: OvertimeKind) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="contoterzismo-caiagromec",
            level_code="3",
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
        (_K.WEEKDAY, "60.27"),
        (_K.SUNDAY, "70.08"),
        (_K.NIGHT, "65.41"),
        (_K.HOLIDAY, "70.08"),
        (_K.REST_DAY, "70.08"),
        (_K.NIGHT_HOLIDAY, "74.76"),
        (_K.NIGHT_SUNDAY, "74.76"),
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
