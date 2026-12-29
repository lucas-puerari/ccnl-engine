"""Area comunicazione art. 27: overtime at 35%, 45%, 50% and 65%.

Coordinated text of 2025, PDF p. 28: "lavoro straordinario: 35%; lavoro
straordinario notturno escluso sabato e prefestivi: 45%; lavoro straordinario
festivo: 50%; lavoro straordinario festivo notturno: 65%".  A Sunday with the
rest on another day is not festivo.  Art. 71 (p. 71) sends the overtime of the
quadri to the treatment of the company, with no rate.

Level 4, March 2026: 1,808.56 / 173 = 10.4541 an hour, 41.8164 for four hours.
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

pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")
_K = OvertimeKind
_DAY = date(2026, 3, 12)


def _result(kind: OvertimeKind, level: str) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="comunicazione-artigianato-confartigianato",
            level_code=level,
            category=WorkerCategory.QUADRO
            if level == "1A"
            else WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(OvertimeEvent(_DAY, Decimal(4), kind=kind),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _paid(kind: OvertimeKind, level: str) -> Decimal:
    items = [i.amount for i in _result(kind, level).pay_items if "_evt0" in i.item_id]
    assert items
    return sum(items, Decimal(0))


@pytest.mark.parametrize(
    ("kind", "level", "pay"),
    [
        (_K.WEEKDAY, "4", "56.45"),
        (_K.SUNDAY, "4", "56.45"),
        (_K.NIGHT, "4", "60.63"),
        (_K.HOLIDAY, "4", "62.72"),
        (_K.REST_DAY, "4", "62.72"),
        (_K.NIGHT_HOLIDAY, "4", "69.00"),
        (_K.WEEKDAY, "1A", "79.34"),
    ],
    ids=[
        "weekday",
        "sunday",
        "night",
        "holiday",
        "rest-day",
        "night-holiday",
        "quadro-weekday",
    ],
)
def test_overtime_by_kind_of_day(kind: OvertimeKind, level: str, pay: str) -> None:
    """Four hours at the four rates, and a quadro on a weekday."""
    assert _paid(kind, level) == Decimal(pay)


def test_the_night_of_a_saturday_is_a_notice() -> None:
    """No rate is printed for the night of a Saturday or a holiday eve."""
    result = _result(_K.NIGHT, "4")
    notices = [i for i in result.issues if i.code == TIER_EXCEPTION]
    assert [i.blocks for i in notices] == [False]
    assert "the night of a Saturday" in notices[0].message


def test_the_company_treatment_of_a_quadro_is_a_notice() -> None:
    """Art. 71 sends the quadri to the company treatment."""
    result = _result(_K.WEEKDAY, "1A")
    notices = [i for i in result.issues if i.code == TIER_EXCEPTION]
    assert [i.blocks for i in notices] == [False]
    assert "art. 71" in notices[0].message
