"""Esercizi cinematografici art. 60: overtime by the hours worked in the day.

CCNL 2023-2026, PDF p. 46: "a) lavoro straordinario 30%"; night "fino ad 8 ore
giornaliere 20%", beyond 40%; rest day 80% and 100%; a festività of art. 61 55%
and 65%.  "Le maggiorazioni suddette non sono cumulabili, intendendosi che la
maggiore assorbe la minore": at night 30% up to the 8th hour, 40% beyond.

Level 4, March 2026: 1,590.07 / 173 = 9.1912 an hour, 36.7646 for four hours.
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
from italian_payroll_engine.working_time.overtime.policies import TIER_NOT_APPLIED

pytestmark = pytest.mark.census("esercizi-cinematografici-anec")
_K = OvertimeKind
_DAY = date(2026, 3, 12)


def _result(kind: OvertimeKind, worked: str | None) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="esercizi-cinematografici-anec",
            level_code="4",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(
                OvertimeEvent(
                    _DAY,
                    Decimal(4),
                    kind=kind,
                    daily_hours_before=None if worked is None else Decimal(worked),
                ),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _paid(kind: OvertimeKind, worked: str) -> Decimal:
    items = [i.amount for i in _result(kind, worked).pay_items if "_evt0" in i.item_id]
    assert items
    return sum(items, Decimal(0))


@pytest.mark.parametrize(
    ("kind", "worked", "pay"),
    [
        (_K.WEEKDAY, "0", "47.79"),
        (_K.SUNDAY, "0", "47.79"),
        (_K.NIGHT, "0", "47.79"),
        (_K.NIGHT, "8", "51.47"),
        (_K.HOLIDAY, "0", "56.99"),
        (_K.HOLIDAY, "8", "60.66"),
        (_K.NIGHT_HOLIDAY, "0", "56.99"),
        (_K.NIGHT_HOLIDAY, "8", "60.66"),
        (_K.REST_DAY, "0", "66.18"),
        (_K.REST_DAY, "8", "73.53"),
    ],
    ids=[
        "weekday",
        "sunday",
        "night",
        "night-9th",
        "holiday",
        "holiday-9th",
        "night-holiday",
        "night-holiday-9th",
        "rest-day",
        "rest-day-9th",
    ],
)
def test_overtime_by_kind_of_day(kind: OvertimeKind, worked: str, pay: str) -> None:
    """Four hours from the first and from the 9th hour of the day."""
    assert _paid(kind, worked) == Decimal(pay)


def test_hours_before_not_stated_are_a_notice() -> None:
    """Without the hours of the day a holiday takes 55% and names the 65%."""
    result = _result(_K.HOLIDAY, None)
    (notice,) = [i for i in result.issues if i.code == TIER_NOT_APPLIED]
    assert "OT_FESTIVO_OLTRE_8" in notice.message
