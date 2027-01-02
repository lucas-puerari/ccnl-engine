"""Forestali, impiegati, art. 37: overtime at 30%, 50%, 60% and 65%.

CCNL of 2021, PDF p. 71: "lavoro straordinario 30%; lavoro notturno 50%; [...]
lavoro straordinario festivo 60%; lavoro festivo notturno 65%".  Art. 11: "tutte
le domeniche" are holidays.  The base is the pay of art. 39 c. 3.

Level I4, March 2026: 1,617.94 / 169 = 9.5736 an hour, 38.2944 for four hours.
Multiply the unrounded four-hour amount by 1.30, 1.50, 1.60 or 1.65.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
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

pytestmark = pytest.mark.census("sistemazioni-idraulico-forestali-impiegati")
_K = OvertimeKind
_DAY = date(2026, 3, 12)


def _elements(superminimo: Decimal) -> tuple[IndividualElement, ...]:
    if not superminimo:
        return ()
    return (IndividualElement(code="superminimo", monthly=superminimo),)


def _paid(kind: OvertimeKind, superminimo: Decimal = Decimal(0)) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="sistemazioni-idraulico-forestali-impiegati",
            level_code="I4",
            category=WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            individual_elements=_elements(superminimo),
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
        (_K.WEEKDAY, "49.78"),
        (_K.SUNDAY, "61.27"),
        (_K.NIGHT, "57.44"),
        (_K.HOLIDAY, "61.27"),
        (_K.REST_DAY, "61.27"),
        (_K.NIGHT_HOLIDAY, "63.19"),
        (_K.NIGHT_SUNDAY, "63.19"),
    ],
    ids=[
        "weekday",
        "sunday",
        "night",
        "holiday",
        "rest-day",
        "night-holiday",
        "night-sunday",
    ],
)
def test_overtime_by_kind_of_day(kind: OvertimeKind, pay: str) -> None:
    """Four hours of overtime by kind of day, from the table of the CCNL."""
    assert _paid(kind) == Decimal(pay)


def test_a_superminimo_is_out_of_the_hour() -> None:
    """Art. 39 c. 3 does not list it."""
    assert _paid(_K.WEEKDAY, Decimal(100)) == Decimal("49.78")
