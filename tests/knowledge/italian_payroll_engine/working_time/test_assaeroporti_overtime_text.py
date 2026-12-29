"""Assaeroporti art. G15: overtime at 25%, 30% and 45%.

CCNL 2025-2027, PDF p. 34, c. 7: "a) straordinario diurno feriale 25%; b)
straordinario diurno nel giorno feriale settimanale non lavorativo 30%; c)
straordinario notturno e festivo 45%".  C. 10: on the pay of art. G19, which has
the "aumenti di merito".

Level 5, March 2026: (1,233.18 + 520.40) / 173 = 10.1363 an hour, 40.5452 for
four hours; with 100 more a month 10.7143, 42.8573.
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

pytestmark = pytest.mark.census("trasporto-aereo-assaeroporti")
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
            ccnl_id="trasporto-aereo-assaeroporti",
            level_code="5",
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
        (_K.WEEKDAY, "50.68"),
        (_K.SUNDAY, "50.68"),
        (_K.NIGHT, "58.79"),
        (_K.HOLIDAY, "58.79"),
        (_K.REST_DAY, "58.79"),
        (_K.NIGHT_HOLIDAY, "58.79"),
        (_K.SATURDAY, "52.71"),
    ],
    ids=[
        "weekday",
        "sunday",
        "night",
        "holiday",
        "rest-day",
        "night-holiday",
        "free-weekday",
    ],
)
def test_overtime_by_kind_of_day(kind: OvertimeKind, pay: str) -> None:
    """Four hours: 25%, 30% on the weekday off, 45%."""
    assert _paid(kind) == Decimal(pay)


def test_a_superminimo_is_in_the_hour() -> None:
    """Art. G19 c. 1 a: the aumenti di merito are monthly pay."""
    assert _paid(_K.WEEKDAY, Decimal(100)) == Decimal("53.57")
