"""Poste art. 74: the overtime hour holds the ratei of the 13th and 14th.

CCNL 2024-2027, PDF p. 145: the hour is 1/156 of minimo tabellare, contingenza,
kept economic positions and "rateo di tredicesima e quattordicesima mensilità";
p. 146: 15%, 30% at night, 30% on a holiday, 50% at night on a holiday.  The
indennità di funzione of the quadri is not listed.  The festivo and the
notturno are on minimo and contingenza alone.

Level D, March 2026: 1,840.90 x 14/12 / 156 = 13.7674 an hour.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import (
    HourlyParentalLeaveEvent,
    LeaveHours,
    ParentalLeaveTaken,
)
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
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
)

pytestmark = pytest.mark.census("poste-italiane-k700")
_K = OvertimeKind
_DAY = date(2026, 3, 12)


def _paid(
    level: str,
    event: HourlyParentalLeaveEvent | NightShiftEvent | OvertimeEvent,
    elements: tuple[IndividualElement, ...] = (),
) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="poste-italiane-k700",
            level_code=level,
            category=WorkerCategory.QUADRO
            if level == "A1"
            else WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            individual_elements=elements,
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
        (_K.WEEKDAY, "63.33"),
        (_K.SUNDAY, "63.33"),
        (_K.NIGHT, "71.59"),
        (_K.HOLIDAY, "71.59"),
        (_K.NIGHT_HOLIDAY, "82.60"),
    ],
    ids=[
        "weekday",
        "sunday",
        "night",
        "holiday",
        "night-holiday",
    ],
)
def test_overtime_by_kind_of_day(kind: OvertimeKind, pay: str) -> None:
    """Four hours of level D: 15%, 30%, 30% and 50%."""
    assert _paid("D", OvertimeEvent(_DAY, Decimal(4), kind=kind)) == Decimal(pay)


def test_an_individual_element_enters_the_hour_and_the_premium() -> None:
    """100.00 more a month: 1,940.90 x 14/12 / 156 x 4 x 1.15 = 66.77."""
    element = IndividualElement(code="posizione_economica", monthly=Decimal(100))
    event = OvertimeEvent(_DAY, Decimal(4), kind=_K.WEEKDAY)
    assert _paid("D", event, (element,)) == Decimal("66.77")


def test_a_quadro_without_the_function_allowance() -> None:
    """2,527.85 x 14/12 / 156 = 18.9049 an hour, x 4 x 1.15, no 333.33."""
    event = OvertimeEvent(_DAY, Decimal(4), kind=_K.WEEKDAY)
    assert _paid("A1", event) == Decimal("86.96")


def test_ordinary_night_hours_have_no_rateo() -> None:
    """A1, eight hours: 2,527.85 / 156 x 8 x 34.59% = 44.84."""
    assert _paid("A1", NightShiftEvent(_DAY, hours=Decimal(8))) == Decimal("44.84")


def test_an_hour_of_parental_leave_of_a_quadro() -> None:
    """Art. 65: 2,527.85 / 156 x 7.2 = 116.67 deducted; the indemnity is 89.01.

    Deducting the indennità di funzione too gives 132.05.
    """
    half_days = tuple(LeaveHours(date(2026, 3, d), Decimal("3.6")) for d in (10, 11))
    leave = HourlyParentalLeaveEvent(
        half_days,
        date(2025, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
        Decimal("7.2"),
        protection_ended_on=date(2025, 9, 1),
    )
    assert _paid("A1", leave) == Decimal("116.67") + Decimal("89.01")
