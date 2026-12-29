"""ANASTE art. 77: overtime at 25%, 40% and 50%, one premium at a time.

CCNL 2026-2028, PDF p. 67, c. 5: "a) lavoro straordinario diurno 25%; b)
notturno 40%; c) domenicale e/o festivo 50%"; c. 6: "Le diverse maggiorazioni
non sono cumulabili fra loro".  The CCNL 2023-2025, p. 58, has the same words.
No rate is printed for the night of a Sunday or a holiday: the larger, 50%.

Level 4, March 2026: 9.5255 an hour, 38.102 for four hours.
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

pytestmark = pytest.mark.census("istituzioni-servizi-socio-assistenziali-anaste")
_K = OvertimeKind
_DAY = date(2026, 3, 12)


def _paid(kind: OvertimeKind) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="istituzioni-servizi-socio-assistenziali-anaste",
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
        (_K.WEEKDAY, "47.63"),
        (_K.NIGHT, "53.34"),
        (_K.HOLIDAY, "57.15"),
        (_K.SUNDAY, "57.15"),
        (_K.NIGHT_HOLIDAY, "57.15"),
        (_K.NIGHT_SUNDAY, "57.15"),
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
    """Four hours: 25%, 40%, then 50% on a Sunday or a holiday, night too."""
    assert _paid(kind) == Decimal(pay)
