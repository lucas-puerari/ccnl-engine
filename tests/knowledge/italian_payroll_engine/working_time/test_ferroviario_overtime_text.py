"""Mobilità, attività ferroviarie art. 74: overtime at 18%, 35% and 50%.

CCNL of 22 May 2025, PDF p. 122: "a) prestazioni straordinarie feriali diurne
[...] 18 %; b) prestazioni feriali notturne [...] e festive diurne [...] 35 %; c)
prestazioni straordinarie festive notturne [...] 50 %".  Art. 29 punto 2.1 lists
the festivi without the Sundays.  The rest day not recovered is overtime (art. 28
punto 3.1), read as festive.

Level C1, March 2026: 2,057.30 / 160 = 12.8581 an hour, 51.4325 for four hours.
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

pytestmark = pytest.mark.census("trasporto-ferroviario-agens")
_K = OvertimeKind
_DAY = date(2026, 3, 12)


def _paid(kind: OvertimeKind) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="trasporto-ferroviario-agens",
            level_code="C1",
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
        (_K.WEEKDAY, "60.69"),
        (_K.SUNDAY, "60.69"),
        (_K.NIGHT, "69.43"),
        (_K.NIGHT_SUNDAY, "69.43"),
        (_K.HOLIDAY, "69.43"),
        (_K.REST_DAY, "69.43"),
        (_K.NIGHT_HOLIDAY, "77.15"),
    ],
    ids=[
        "weekday",
        "sunday",
        "night",
        "night-sunday",
        "holiday",
        "rest-day",
        "night-holiday",
    ],
)
def test_overtime_by_kind_of_day(kind: OvertimeKind, pay: str) -> None:
    """Four hours: 18%, then 35% at night or on a holiday, 50% for both."""
    assert _paid(kind) == Decimal(pay)
