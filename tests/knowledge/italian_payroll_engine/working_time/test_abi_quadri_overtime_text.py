"""ABI: the quadri direttivi are out of the overtime of the aree professionali.

Text of 23 November 2023, art. 44 c. 2 (PDF p. 70): "limitatamente al personale
appartenente alle 2 aree professionali, il compenso per lavoro straordinario";
"per i quadri direttivi gli interventi effettuati vanno tenuti in considerazione
ai fini dell'autogestione della prestazione lavorativa di cui all'art. 96".
Art. 96 c. 5 (p. 132) gives back the holidays and Saturdays worked with time off
on another day.  Not given back, the hour is paid plain: the reading that favours
the worker, since the text does not say.

QD1, March 2026: 3,743.21 / 204.92 = 18.2667 an hour, 73.07 for four hours (91.33
with the 25% before).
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
from italian_payroll_engine.working_time.inputs import (
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
    OvertimeKind,
)

pytestmark = pytest.mark.census("bancari-abi")
_K = OvertimeKind
_DAY = date(2026, 3, 12)


def _paid(level: str, kind: OvertimeKind | HolidayWorkKind) -> Decimal:
    event = (
        OvertimeEvent(_DAY, Decimal(4), kind=kind)
        if isinstance(kind, OvertimeKind)
        else HolidayWorkEvent(_DAY, hours=Decimal(8), kind=kind)
    )
    quadro = level.startswith("QD")
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="bancari-abi",
            level_code=level,
            category=WorkerCategory.QUADRO if quadro else WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(event,),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    items = [i.amount for i in result.pay_items if "_evt0" in i.item_id]
    assert items
    return sum(items, Decimal(0))


@pytest.mark.parametrize(
    "kind",
    [_K.WEEKDAY, _K.SUNDAY, _K.NIGHT, _K.NIGHT_SUNDAY],
    ids=["weekday", "sunday", "night", "night-sunday"],
)
@pytest.mark.parametrize("level", ["QD1", "QD2", "QD3", "QD4"])
def test_no_pay_past_the_normal_hours(level: str, kind: OvertimeKind) -> None:
    """The quadro manages the time; a Sunday has its rest on another day."""
    assert _paid(level, kind) == Decimal("0.00")


@pytest.mark.parametrize(
    "kind",
    [_K.SATURDAY, _K.HOLIDAY, _K.REST_DAY, _K.NIGHT_HOLIDAY],
    ids=["saturday", "holiday", "rest-day", "night-holiday"],
)
def test_a_free_day_not_given_back_is_the_plain_hour(kind: OvertimeKind) -> None:
    """Four hours at QD1, without a premium."""
    assert _paid("QD1", kind) == Decimal("73.07")


@pytest.mark.parametrize(
    ("kind", "pay"),
    [
        (HolidayWorkKind.REST_DAY, "146.13"),
        (HolidayWorkKind.SUNDAY, "0.00"),
        (HolidayWorkKind.HOLIDAY, "146.13"),
    ],
    ids=["rest-day", "sunday", "holiday"],
)
def test_ordinary_hours_on_a_free_day_take_no_premium(
    kind: HolidayWorkKind, pay: str
) -> None:
    """Eight hours at QD1: plain when not given back, nothing when given back."""
    assert _paid("QD1", kind) == Decimal(pay)


def test_the_aree_professionali_keep_their_overtime() -> None:
    """The 25% of the article."""
    assert _paid("3A4", _K.WEEKDAY) == Decimal("81.54")
