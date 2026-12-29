"""Consorzi agrari art. 23: overtime at 25% and 50%.

CCNL 2024-2027, PDF p. 24 and 25: by day "maggiorata del 25%" (c. 7); at night
and on a holiday "maggiorata del 50%" (c. 10).  C. 8: the first two levels have
"compenso alcuno" on the working days.  C. 13: the hour is on letters a, b and c
of art. 33, over 169, without the indennità di funzione.

March 2026: level 4 (1,375.68 + 526.95) / 169 = 11.2582 an hour, 45.0327 for
four hours; level 2 (2,002.97 + 538.73) / 169 = 15.0396, 60.1586.  With 100 more
a month level 4 has 11.8499, 47.3995.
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

pytestmark = pytest.mark.census("consorzi-agrari-assocap")
_K = OvertimeKind
_QUADRI = {"Q": WorkerCategory.QUADRO}
_DAY = date(2026, 3, 12)


def _elements(superminimo: Decimal) -> tuple[IndividualElement, ...]:
    if not superminimo:
        return ()
    return (IndividualElement(code="superminimo", monthly=superminimo),)


def _paid(kind: OvertimeKind, level: str, superminimo: Decimal = Decimal(0)) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="consorzi-agrari-assocap",
            level_code=level,
            category=WorkerCategory.QUADRO
            if level == "Q"
            else WorkerCategory.IMPIEGATO,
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
    ("kind", "level", "pay"),
    [
        (_K.WEEKDAY, "4", "56.29"),
        (_K.SUNDAY, "4", "56.29"),
        (_K.NIGHT, "4", "67.55"),
        (_K.HOLIDAY, "4", "67.55"),
        (_K.REST_DAY, "4", "67.55"),
        (_K.NIGHT_HOLIDAY, "4", "67.55"),
        (_K.NIGHT_SUNDAY, "4", "67.55"),
        (_K.WEEKDAY, "Q", "0.00"),
        (_K.NIGHT, "2", "0.00"),
        (_K.HOLIDAY, "2", "90.24"),
    ],
    ids=[
        "weekday",
        "sunday",
        "night",
        "holiday",
        "rest-day",
        "night-holiday",
        "night-sunday",
        "level-Q",
        "level-2",
        "level-2-holiday",
    ],
)
def test_overtime_by_kind_of_day(kind: OvertimeKind, level: str, pay: str) -> None:
    """Four hours; no pay on a working day for the first two levels."""
    assert _paid(kind, level) == Decimal(pay)


def test_a_superminimo_is_in_the_hour() -> None:
    """Art. 33 c. 1 c: the aumenti di merito and the assegno alla persona."""
    assert _paid(_K.WEEKDAY, "4", Decimal(100)) == Decimal("59.25")
