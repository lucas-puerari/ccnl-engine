"""Federcasa art. 44: overtime at 15%, 30% and 50%, with the 13th and 14th.

CCNL 2022-2024, PDF p. 41: "straordinario feriale: 15%; [...] festivo: 30%; [...]
notturno: 30%; [...] notturno festivo: 50%".  Art. 71 c. 5, p. 64: the hour is
"1/156 della retribuzione individuale mensile, maggiorata delle quote di
tredicesima e quattordicesima"; c. 3: base pay and seniority alone.

Level B1, March 2026: 2,084.39 x 14/12 / 156 = 15.5884 an hour, 62.3535 for four
hours.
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

pytestmark = pytest.mark.census("federcasa")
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
            ccnl_id="federcasa",
            level_code="B1",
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
        (_K.WEEKDAY, "71.71"),
        (_K.SUNDAY, "71.71"),
        (_K.NIGHT, "81.06"),
        (_K.HOLIDAY, "81.06"),
        (_K.REST_DAY, "81.06"),
        (_K.NIGHT_HOLIDAY, "93.53"),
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
    """Four hours: a Sunday with the rest on another day is not festivo."""
    assert _paid(kind) == Decimal(pay)


def test_a_superminimo_is_out_of_the_hour() -> None:
    """Art. 71 c. 4 puts it in the retribuzione globale alone."""
    assert _paid(_K.WEEKDAY, Decimal(100)) == Decimal("71.71")
