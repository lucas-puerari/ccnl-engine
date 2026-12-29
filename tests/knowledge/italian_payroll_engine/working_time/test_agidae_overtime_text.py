"""AGIDAE scuola art. 52: overtime at 35%, 40%, 50% and 60%.

CCNL 2024-2027, PDF p. 34, c. 10: "diurno: 35%; notturno: 40%; festivo: 50%;
notturno festivo: 60%", for the "personale non docente" (c. 7, p. 33).  C. 3:
"È considerato festivo il lavoro prestato nelle domeniche".

Level L3, March 2026: 1,767.98 / 164 = 10.7804 an hour, 43.1215 for four hours.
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
from italian_payroll_engine.working_time.overtime.tier.policies import TIER_EXCEPTION

pytestmark = pytest.mark.census("scuole-private-agidae")
_K = OvertimeKind
_DAY = date(2026, 3, 12)


def _result(kind: OvertimeKind) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="scuole-private-agidae",
            level_code="L3",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(OvertimeEvent(_DAY, Decimal(4), kind=kind),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _paid(kind: OvertimeKind) -> Decimal:
    items = [i.amount for i in _result(kind).pay_items if "_evt0" in i.item_id]
    assert items
    return sum(items, Decimal(0))


@pytest.mark.parametrize(
    ("kind", "pay"),
    [
        (_K.WEEKDAY, "58.21"),
        (_K.NIGHT, "60.37"),
        (_K.HOLIDAY, "64.68"),
        (_K.SUNDAY, "64.68"),
        (_K.NIGHT_HOLIDAY, "68.99"),
        (_K.NIGHT_SUNDAY, "68.99"),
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
    """Four hours: a Sunday is paid as a holiday."""
    assert _paid(kind) == Decimal(pay)


def test_the_hours_of_a_docente_are_a_notice() -> None:
    """Art. 49 governs the extra hours of the teachers."""
    result = _result(_K.WEEKDAY)
    notices = [i for i in result.issues if i.code == TIER_EXCEPTION]
    assert [i.blocks for i in notices] == [False]
    assert "a docente" in notices[0].message
