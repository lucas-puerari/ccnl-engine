"""Autostrade e trafori art. 68: overtime at 30%, 50%, 65% and 85%.

CCNL of 18 July 2023, PDF p. 133: "a) diurno feriale 30%; b) notturno feriale
50%; c) diurno festivo 65%; d) notturno festivo 85%".  Art. 35 c. 2, p. 63: the
monthly pay "aumentata di 1/12 di tredicesima e di 1/12 di premio annuo", over
167.  Art. 74 c. 1: stipendio, contingenza and the element of 1997.

Level B, March 2026: (2,388.35 + 529.40 + 81.34) x 14/12 / 167 = 20.9517 an hour,
83.8069 for four hours; with 100 more a month 21.6503, 86.6013.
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

pytestmark = pytest.mark.census("autostrade-trafori")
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
            ccnl_id="autostrade-trafori",
            level_code="B",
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
        (_K.WEEKDAY, "108.95"),
        (_K.SUNDAY, "108.95"),
        (_K.NIGHT, "125.71"),
        (_K.HOLIDAY, "138.28"),
        (_K.REST_DAY, "138.28"),
        (_K.NIGHT_HOLIDAY, "155.04"),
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
    """Four hours; a Sunday with the rest on another day is a working day."""
    assert _paid(kind) == Decimal(pay)


def test_a_superminimo_is_in_the_hour() -> None:
    """Art. 74 c. 1 a: the superminimo is part of the stipendio."""
    assert _paid(_K.WEEKDAY, Decimal(100)) == Decimal("112.58")
