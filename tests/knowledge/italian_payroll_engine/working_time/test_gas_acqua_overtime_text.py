"""Gas acqua art. 27: overtime at 30%, 35%, 38% and 45%, up to level 6.

CCNL 2025-2027, PDF p. 105, c. 12: "feriale diurno: 30%; feriale notturno: 35%;
festivo diurno: 38%; festivo notturno: 45%"; c. 11: festivo is a festività "dai
lavoratori non addetti a turni ovvero nel giorno stabilito di riposo per i
lavoratori addetti a turni"; c. 16: it "non trova applicazione nei confronti dei
lavoratori inquadrati nei livelli superiori al 6°".  Art. 29 c. 2, p. 108: with the
rest on another day "la domenica viene ad essere considerata giorno lavorativo".

Level 4, March 2026: 2,287.08 / 167 = 13.6951 an hour, 54.7804 for four hours.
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

pytestmark = pytest.mark.census("gas-acqua-utilitalia")
_K = OvertimeKind
_DAY = date(2026, 3, 12)


def _result(kind: OvertimeKind, level: str, shift: bool) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="gas-acqua-utilitalia",
            level_code=level,
            category=WorkerCategory.QUADRO
            if level == "Q"
            else WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(
                OvertimeEvent(_DAY, Decimal(4), kind=kind, in_periodic_shift=shift),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _paid(kind: OvertimeKind, level: str, shift: bool) -> Decimal:
    items = [
        i.amount for i in _result(kind, level, shift).pay_items if "_evt0" in i.item_id
    ]
    assert items
    return sum(items, Decimal(0))


@pytest.mark.parametrize(
    ("kind", "level", "shift", "pay"),
    [
        (_K.WEEKDAY, "4", False, "71.21"),
        (_K.NIGHT, "4", False, "73.95"),
        (_K.HOLIDAY, "4", False, "75.60"),
        (_K.NIGHT_HOLIDAY, "4", False, "79.43"),
        (_K.REST_DAY, "4", False, "75.60"),
        (_K.SUNDAY, "4", False, "71.21"),
        (_K.NIGHT_SUNDAY, "4", False, "73.95"),
        (_K.HOLIDAY, "4", True, "71.21"),
        (_K.SUNDAY, "4", True, "71.21"),
        (_K.REST_DAY, "4", True, "75.60"),
        (_K.NIGHT_SUNDAY, "4", True, "73.95"),
        (_K.NIGHT_HOLIDAY, "4", True, "79.43"),
        (_K.WEEKDAY, "7", False, "0.00"),
        (_K.NIGHT, "8", False, "0.00"),
        (_K.HOLIDAY, "Q", False, "0.00"),
    ],
    ids=[
        "weekday",
        "night",
        "holiday",
        "night-holiday",
        "rest-day",
        "sunday",
        "night-sunday",
        "shift-holiday",
        "shift-sunday",
        "shift-rest-day",
        "shift-night-sunday",
        "shift-night-holiday",
        "level-7",
        "level-8",
        "level-Q",
    ],
)
def test_overtime_by_kind_of_day(
    kind: OvertimeKind, level: str, shift: bool, pay: str
) -> None:
    """The four rates, the turnisti, and no pay above level 6."""
    assert _paid(kind, level, shift) == Decimal(pay)


def test_the_night_of_a_holiday_of_the_turn_is_a_notice() -> None:
    """On shifts the night is festivo on the rest day alone."""
    result = _result(_K.NIGHT_HOLIDAY, "4", True)
    notices = [i for i in result.issues if i.code == TIER_EXCEPTION]
    assert [i.blocks for i in notices] == [False]
    assert "not the rest day of the turn" in notices[0].message
