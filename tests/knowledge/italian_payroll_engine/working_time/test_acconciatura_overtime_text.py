"""Acconciatura art. 16: overtime at 25%, and at 50% by night or on a holiday.

PDF p. 23: "lavoro straordinario 25%; lavoro notturno/festivo 35%; lavoro
straordinario notturno e festivo 50%"; festivo is the work "nelle domeniche o nei
giorni di riposo compensativo o nelle festività".  The last row is read as night
or holiday; the other reading leaves the 35% to one of them alone, 45.94.

Level 3, March 2026: 34.0324 for four hours.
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

pytestmark = pytest.mark.census("acconciatura-estetica-confartigianato")
_K = OvertimeKind
_DAY = date(2026, 3, 12)


def _paid(kind: OvertimeKind) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="acconciatura-estetica-confartigianato",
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
        (_K.WEEKDAY, "42.54"),
        (_K.NIGHT, "51.05"),
        (_K.HOLIDAY, "51.05"),
        (_K.SUNDAY, "51.05"),
        (_K.NIGHT_HOLIDAY, "51.05"),
        (_K.NIGHT_SUNDAY, "51.05"),
    ],
    ids=[
        "weekday",
        "night",
        "holiday",
        "sunday",
        "night-holiday",
        "night-sunday",
    ],
)
def test_overtime_by_kind_of_day(kind: OvertimeKind, pay: str) -> None:
    """Four hours: 25% on a weekday, 50% at night, on a holiday or a Sunday."""
    assert _paid(kind) == Decimal(pay)
