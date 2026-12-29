"""BCC: the quadri direttivi are out of the overtime of the aree professionali.

Text of 19 December 2024, art. 98 (PDF p. 113 and 114): "criteri di autogestione
individuale", given back in "intere giornate o parti delle stesse".  For work on
a holiday or a free Saturday "sarà concesso esonero dal servizio in altro giorno;
non potendosi procedere a tal esonero, sarà pagata una quota corrispondente di
retribuzione": the hour without a premium.  Art. 128 (p. 138), with the
percentages, stands in the part of the aree professionali.

QD1, March 2026: 3,743.21 / 160 = 23.3951 an hour, 93.58 for four hours (116.98 with
the 25% before).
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

pytestmark = pytest.mark.census("bcc-credito-cooperativo")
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
            ccnl_id="bcc-credito-cooperativo",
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
    assert _paid("QD1", kind) == Decimal("93.58")


@pytest.mark.parametrize(
    ("kind", "pay"),
    [
        (HolidayWorkKind.HOLIDAY, "187.16"),
        (HolidayWorkKind.REST_DAY, "187.16"),
    ],
    ids=["holiday", "rest-day"],
)
def test_ordinary_hours_on_a_free_day_take_no_premium(
    kind: HolidayWorkKind, pay: str
) -> None:
    """Eight hours at QD1: plain when not given back, nothing when given back."""
    assert _paid("QD1", kind) == Decimal(pay)


def test_the_aree_professionali_keep_their_overtime() -> None:
    """The 25% of the article."""
    assert _paid("3AP4", _K.WEEKDAY) == Decimal("104.43")
