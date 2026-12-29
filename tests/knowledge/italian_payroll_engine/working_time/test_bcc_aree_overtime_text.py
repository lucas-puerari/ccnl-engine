"""BCC artt. 126 to 128: overtime and holiday work of the aree professionali.

Text of 19 December 2024, art. 128 (PDF p. 138): overtime 25% "in giorno
feriale", 30% "il sabato o il lunedì", 55% at night, 65% at night on a holiday;
25% for the ordinary hours of a holiday or of the rest day, "calcolato sulla
base della retribuzione oraria maggiorata".  Art. 127 (p. 137): the rest day
worked gives the time off "oltre che al compenso di cui all'art. 128", so the
hour and the premium.

3AP4, March 2026: 3,341.90 / 160 = 20.8869 an hour, 83.5475 for four hours and
167.095 for eight.  Daytime overtime on a holiday has no rate of its own: the
25%, once; the two premiums added would give 125.32.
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
    ("kind", "pay"),
    [
        (_K.WEEKDAY, "104.43"),
        (_K.SATURDAY, "108.61"),
        (_K.HOLIDAY, "104.43"),
        (_K.REST_DAY, "104.43"),
        (_K.NIGHT, "129.50"),
        (_K.NIGHT_HOLIDAY, "137.85"),
    ],
    ids=["weekday", "saturday", "holiday", "rest-day", "night", "night-holiday"],
)
def test_overtime_by_kind_of_day(kind: OvertimeKind, pay: str) -> None:
    """Four hours: 25%, 30%, 25%, 25%, 55% and 65%."""
    assert _paid("3AP4", kind) == Decimal(pay)


@pytest.mark.parametrize(
    "kind",
    [HolidayWorkKind.HOLIDAY, HolidayWorkKind.REST_DAY],
    ids=["holiday", "rest-day"],
)
def test_ordinary_hours_are_paid_with_the_premium(kind: HolidayWorkKind) -> None:
    """Eight hours and the 25%, 167.095 x 1.25."""
    assert _paid("3AP4", kind) == Decimal("208.87")
