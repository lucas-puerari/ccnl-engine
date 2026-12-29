"""ANIA arts. 104 to 106: overtime at 25%, 30% and 45%.

CCNL text of 2018, PDF p. 78: working day "aumentata del 25%", night "elevato al
45%", holiday "aumentata del 30%"; on the rest day "30% della paga oraria [...]
nonché al riposo compensativo".  The hour is "un dodicesimo della retribuzione
annua contrattuale" over 160, and the pay comes in 14 months.  The rules stop at
the 6th level: none for the Funzionari.

Level L4, March 2026: 2,170.82 x 14/12 / 160 = 15.8289 an hour, 63.3156 for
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

pytestmark = pytest.mark.census("assicurazioni-ania")
_K = OvertimeKind
_QUADRI = {"L7": WorkerCategory.QUADRO}
_DAY = date(2026, 3, 12)


def _paid(kind: OvertimeKind, level: str) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="assicurazioni-ania",
            level_code=level,
            category=WorkerCategory.QUADRO
            if level == "L7"
            else WorkerCategory.IMPIEGATO,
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
    ("kind", "level", "pay"),
    [
        (_K.WEEKDAY, "L4", "79.14"),
        (_K.SUNDAY, "L4", "82.31"),
        (_K.NIGHT, "L4", "91.81"),
        (_K.HOLIDAY, "L4", "82.31"),
        (_K.REST_DAY, "L4", "18.99"),
        (_K.NIGHT_HOLIDAY, "L4", "91.81"),
        (_K.NIGHT_SUNDAY, "L4", "91.81"),
        (_K.WEEKDAY, "L7", "0.00"),
    ],
    ids=[
        "weekday",
        "sunday",
        "night",
        "holiday",
        "rest-day",
        "night-holiday",
        "night-sunday",
        "level-L7",
    ],
)
def test_overtime_by_kind_of_day(kind: OvertimeKind, level: str, pay: str) -> None:
    """Four hours; on the rest day the hour comes back as time off."""
    assert _paid(kind, level) == Decimal(pay)
