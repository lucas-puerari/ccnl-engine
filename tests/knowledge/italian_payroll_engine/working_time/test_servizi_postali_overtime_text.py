"""Servizi postali in appalto art. 17: overtime at 30%, 50% and 65%.

CCNL of 21 December 2023, PDF p. 33, c. 5: "lavoro straordinario feriale 30%;
[...] notturno 50%; [...] festivo 65%"; c. 8, the impiegati alone, on a Sunday
with the rest on another day: "per le ore straordinarie 50%"; c. 9: "non sono
cumulabili", so the night of a holiday takes the larger, 65%.

Level 3, March 2026: 1,509.09 / 173 = 8.7231 an hour, 34.8923 for four hours.
C. 10: the percentages are "per gli operai sulla retribuzione base oraria; per
gli impiegati sulla retribuzione globale", which has the scatti (art. 32 c. 2).
Hired in January 2015 an impiegato has four, 4 x 56.86 = 227.44: the premium is
1,736.53 / 173 x 30% x 4 = 12.05, with the hours 46.94.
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
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind

pytestmark = pytest.mark.census("servizi-postali-appalto-fise")
_K = OvertimeKind
_DAY = date(2026, 3, 12)


def _paid(
    category: WorkerCategory, kind: OvertimeKind, hired: date = date(2025, 1, 1)
) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="servizi-postali-appalto-fise",
            level_code="3",
            category=category,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(hired, None),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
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
    ("category", "kind", "pay"),
    [
        (WorkerCategory.OPERAIO, _K.WEEKDAY, "45.36"),
        (WorkerCategory.OPERAIO, _K.SUNDAY, "45.36"),
        (WorkerCategory.OPERAIO, _K.NIGHT, "52.34"),
        (WorkerCategory.OPERAIO, _K.HOLIDAY, "57.57"),
        (WorkerCategory.OPERAIO, _K.REST_DAY, "57.57"),
        (WorkerCategory.OPERAIO, _K.NIGHT_HOLIDAY, "57.57"),
        (WorkerCategory.IMPIEGATO, _K.WEEKDAY, "45.36"),
        (WorkerCategory.IMPIEGATO, _K.SUNDAY, "52.34"),
        (WorkerCategory.IMPIEGATO, _K.NIGHT, "52.34"),
        (WorkerCategory.IMPIEGATO, _K.HOLIDAY, "57.57"),
        (WorkerCategory.IMPIEGATO, _K.REST_DAY, "57.57"),
        (WorkerCategory.IMPIEGATO, _K.NIGHT_HOLIDAY, "57.57"),
    ],
    ids=[
        "operaio-weekday",
        "operaio-sunday",
        "operaio-night",
        "operaio-holiday",
        "operaio-rest-day",
        "operaio-night-holiday",
        "impiegato-weekday",
        "impiegato-sunday",
        "impiegato-night",
        "impiegato-holiday",
        "impiegato-rest-day",
        "impiegato-night-holiday",
    ],
)
def test_overtime_by_kind_of_day(
    category: WorkerCategory, kind: OvertimeKind, pay: str
) -> None:
    """Four hours by category: the Sunday differs."""
    assert _paid(category, kind) == Decimal(pay)


@pytest.mark.parametrize(
    ("category", "pay"),
    [(WorkerCategory.OPERAIO, "45.36"), (WorkerCategory.IMPIEGATO, "46.94")],
    ids=["operaio", "impiegato"],
)
def test_the_premium_of_an_impiegato_counts_the_scatti(
    category: WorkerCategory, pay: str
) -> None:
    """The percentage is on the retribuzione globale for the impiegati alone."""
    assert _paid(category, _K.WEEKDAY, date(2015, 1, 1)) == Decimal(pay)
