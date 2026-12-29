"""Recapito FISE art. 18: overtime at 25%, 50%, 65% and 75%.

CCNL 2010-2012, PDF p. 29, c. 8: "lavoro supplementare o straordinario diurno
feriale 25%; [...] notturno 50%; [...] festivo 65%; [...] notturno festivo
75%".  Art. 20 c. 2: a Sunday with the rest on another day is "giorno
lavorativo".  The renewal of 2023 keeps the article.

Level 4, March 2026: 1,567.59 / 173 = 9.0612 an hour, 36.2449 for four hours.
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

pytestmark = pytest.mark.census("recapito-corrispondenza-fise")
_K = OvertimeKind
_DAY = date(2026, 3, 12)


def _paid(kind: OvertimeKind) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="recapito-corrispondenza-fise",
            level_code="4",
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
        (_K.WEEKDAY, "45.31"),
        (_K.SUNDAY, "45.31"),
        (_K.NIGHT, "54.37"),
        (_K.HOLIDAY, "59.80"),
        (_K.REST_DAY, "59.80"),
        (_K.NIGHT_HOLIDAY, "63.43"),
    ],
    ids=[
        "weekday",
        "sunday",
        "night",
        "holiday",
        "rest-day",
        "night-holiday",
    ],
)
def test_overtime_by_kind_of_day(kind: OvertimeKind, pay: str) -> None:
    """Four hours at the four rates; the Sunday is a working day."""
    assert _paid(kind) == Decimal(pay)
