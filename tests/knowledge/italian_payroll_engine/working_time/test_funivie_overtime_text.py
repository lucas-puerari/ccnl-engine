"""Funivie art. 14: overtime at 20% and 50%.

Coordinated text of 2025, PDF p. 26: "a. lavoro straordinario diurno 20 %; [...]
d. lavoro straordinario notturno 50 %; e. lavoro straordinario festivo 50 %; f.
lavoro straordinario festivo notturno 50 %".  Art. 18 c. 2 d puts the "assegni
personali" in the pay the hour is computed on.

Level 4, March 2026: (1,504.59 + 517.73) / 173 = 11.6897 an hour, 46.7588 for
four hours; with 100 more a month 12.2677, 49.0710.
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

pytestmark = pytest.mark.census("funivie-anef")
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
            ccnl_id="funivie-anef",
            level_code="4",
            category=WorkerCategory.OPERAIO,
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
        (_K.WEEKDAY, "56.11"),
        (_K.SUNDAY, "56.11"),
        (_K.NIGHT, "70.14"),
        (_K.HOLIDAY, "70.14"),
        (_K.REST_DAY, "70.14"),
        (_K.NIGHT_HOLIDAY, "70.14"),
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
    """Four hours: 20%, 50% at night, on a holiday and on the rest day."""
    assert _paid(kind) == Decimal(pay)


def test_a_superminimo_is_in_the_hour() -> None:
    """Art. 18 c. 2 d: the assegni personali are ordinary pay."""
    assert _paid(_K.WEEKDAY, Decimal(100)) == Decimal("58.89")
