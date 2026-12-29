"""Carta art. 21: overtime at 30%, 55% and 80%.

CCNL of 28 July 2021, PDF p. 35 and 36: "lavoro straordinario diurno collegato
con l'orario normale: 30%", "lavoro festivo: 55%", night 55%, "lavoro domenicale
con riposo compensativo: [...] per le ore straordinarie: 80%", and "la maggiore
assorbe la minore".

Level C1S, March 2026: 1,924.37 / 173 = 11.1235 an hour, 44.4941 for four
hours; with 100 more a month 11.7016, 46.8062.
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

pytestmark = pytest.mark.census("carta-cartone-assocarta")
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
            ccnl_id="carta-cartone-assocarta",
            level_code="C1S",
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
        (_K.WEEKDAY, "57.84"),
        (_K.SUNDAY, "80.09"),
        (_K.NIGHT, "68.97"),
        (_K.HOLIDAY, "68.97"),
        (_K.REST_DAY, "68.97"),
        (_K.NIGHT_HOLIDAY, "68.97"),
        (_K.NIGHT_SUNDAY, "80.09"),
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


def test_a_superminimo_is_in_the_hour() -> None:
    """Art. 49: "la somma di quanto compete" each month in the ordinary way."""
    assert _paid(_K.WEEKDAY, Decimal(100)) == Decimal("60.85")
