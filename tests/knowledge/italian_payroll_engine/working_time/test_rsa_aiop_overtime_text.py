"""RSA AIOP: overtime at 15%, then 20%, and at 30% and 50%.

CCNL of 2012 art. 52, PDF p. 26: "una maggiorazione del 15%"; "in orario notturno
o nei giorni considerati festivi (diurno) [...] maggiorata del 30%"; "in orario
notturno nei giorni considerati festivi [...] 50%".  CCNL of 10 December 2026
art. 57, p. 38: 20% by day, the rest alike, over 165 (art. 56).

Level D1: March 2026, 1,419.80 / 173 = 8.2069 an hour, 32.8277 for four hours;
15 December 2026, 1,419.80 / 165 = 8.6048, 34.4194.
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

pytestmark = pytest.mark.census("rsa-aiop")
_K = OvertimeKind


def _paid(kind: OvertimeKind, month: int) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=month),
            payment_date=date(2026, month, 27),
            ccnl_id="rsa-aiop",
            level_code="D1",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(OvertimeEvent(date(2026, month, 15), Decimal(4), kind=kind),),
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
        (_K.WEEKDAY, 3, "37.75"),
        (_K.SUNDAY, 3, "37.75"),
        (_K.NIGHT, 3, "42.68"),
        (_K.HOLIDAY, 3, "42.68"),
        (_K.REST_DAY, 3, "42.68"),
        (_K.NIGHT_HOLIDAY, 3, "49.24"),
        (_K.WEEKDAY, 12, "41.30"),
        (_K.NIGHT, 12, "44.75"),
        (_K.HOLIDAY, 12, "44.75"),
        (_K.REST_DAY, 12, "44.75"),
        (_K.NIGHT_HOLIDAY, 12, "51.63"),
    ],
    ids=[
        "weekday",
        "sunday",
        "night",
        "holiday",
        "rest-day",
        "night-holiday",
        "weekday-2026",
        "night-2026",
        "holiday-2026",
        "rest-day-2026",
        "night-holiday-2026",
    ],
)
def test_overtime_by_kind_of_day(kind: OvertimeKind, month: int, pay: str) -> None:
    """The rates of 2012, and those of the CCNL of December 2026."""
    assert _paid(kind, month) == Decimal(pay)
