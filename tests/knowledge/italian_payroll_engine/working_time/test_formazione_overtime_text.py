"""Formazione professionale art. 38: overtime at 15%, 30% and 50%.

CCNL 2024, PDF p. 48 and 49: "maggiorato del 15%"; "in orario notturno o nei
giorni considerati festivi per legge [...] 30%"; "in orario notturno nei giorni
considerati festivi per legge [...] 50%".  A Sunday with the rest on another day
is paid as a working day: whether it is a holiday "per legge" is open.

Level V, March 2026: 2,057.63 / 156 = 13.1899 an hour, 52.7597 for four hours.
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

pytestmark = pytest.mark.census("formazione-professionale")
_K = OvertimeKind
_DAY = date(2026, 3, 12)


def _paid(kind: OvertimeKind) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="formazione-professionale",
            level_code="V",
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
        (_K.WEEKDAY, "60.67"),
        (_K.SUNDAY, "60.67"),
        (_K.NIGHT, "68.59"),
        (_K.HOLIDAY, "68.59"),
        (_K.REST_DAY, "68.59"),
        (_K.NIGHT_HOLIDAY, "79.14"),
        (_K.NIGHT_SUNDAY, "68.59"),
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
