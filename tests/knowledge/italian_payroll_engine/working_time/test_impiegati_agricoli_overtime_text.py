"""Impiegati agricoli artt. 20 and 21: overtime at 30%, 50%, 60% and 65%.

CCNL 2024-2027, PDF p. 27: "a) lavoro straordinario 30% b) notturno 50% [...]
d) straordinario festivo 60% e) festivo notturno 65%"; art. 21 gives overtime on
a Sunday the last two.  Overtime at night has no rate of its own: 50%, and 80%
if the two premiums were added up.

Level 3, March 2026: 33.5611 for four hours.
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

pytestmark = pytest.mark.census("impiegati-tecnici-agricoli")
_K = OvertimeKind
_DAY = date(2026, 3, 12)


def _paid(kind: OvertimeKind) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="impiegati-tecnici-agricoli",
            level_code="3",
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
        (_K.WEEKDAY, "43.63"),
        (_K.NIGHT, "50.34"),
        (_K.HOLIDAY, "53.70"),
        (_K.SUNDAY, "53.70"),
        (_K.NIGHT_HOLIDAY, "55.37"),
        (_K.NIGHT_SUNDAY, "55.37"),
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
    """Four hours: 30%, 50%, 60% on a holiday or a Sunday, 65% at night."""
    assert _paid(kind) == Decimal(pay)
