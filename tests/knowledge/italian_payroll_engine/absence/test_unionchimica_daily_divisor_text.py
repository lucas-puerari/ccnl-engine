"""Unionchimica arts. 19, 24 and 25, Chimica - Concia (2009, pp. 147-161).

Art. 24: "La retribuzione giornaliera si ottiene dividendo la retribuzione
mensile per 25", the retribuzione mensile being art. 25 A points 1)-3)
(minimum, increments, merit increases: not the ad personam element nor the
function allowance of art. 25 B); the unworked hours are deducted at
"retribuzione mensile / ore lavorative del mese", the hours of the whole
schedule "come se non vi fossero state assenze di alcun genere".

Art. 19, nota a verbale for Chimica-Concia: "Il trattamento economico delle
festività cadenti di domenica e della Pasqua, dal 1.5.1994, è ricompreso nei
minimi tabellari"; only the civil holidays of L. 260/1949 art. 5 stay paid
there. A holiday of art. 19 b) on the compensatory rest day or on another
holiday still pays "l'intera retribuzione giornaliera".

Level C, monthly 2033.35 in 2026, 2088.59 in April 2027:

- All Saints on Sunday 1 November 2026: nothing; 25 April 2027, a Sunday:
  2088.59 / 25 = 83.54;
- level H quadro, 3243.27 in April 2027 and an IND_FUN of 160: 129.73;
- rest day on Tuesday: the Immaculate Conception on Tuesday 8 December
  2026 pays 81.33; on a Sunday rest day, nothing;
- one unpaid day in March 2026 (22 weekdays): 2033.35 / 22 = 92.43;
- hired on Monday 16 March 2026, 12 of 22 weekdays: 1109.10.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

_ID = "chimica-affini-pmi-unionchimica"


def _run(
    year: int,
    month: int,
    *,
    level: str = "C",
    hired: date = date(2025, 1, 1),
    events: tuple[AbsenceEvent, ...] = (),
    rest: Weekday = Weekday.SUNDAY,
) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=year, month=month),
            payment_date=date(year, month, 27),
            ccnl_id=_ID,
            level_code=level,
            category=WorkerCategory.QUADRO if level == "H" else WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(hired, None),
            events=events,
            weekly_rest_day=rest,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _amounts(result: PeriodResult, prefix: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.item_id.startswith(prefix)]


def test_the_hourly_pay_is_a_hundred_and_seventy_fifth() -> None:
    """The monthly pay over 175."""
    divisor = load_ccnl(_ID).parameters.hourly_divisor
    assert divisor.value_at(date(2026, 6, 1)) == Decimal(175)


@pytest.mark.parametrize(
    ("year", "month", "level", "paid"),
    [
        (2026, 11, "C", []),
        (2027, 4, "C", ["83.54"]),
        (2027, 4, "H", ["129.73"]),
    ],
    ids=["all-saints", "liberation-day", "quadro-without-function-allowance"],
)
def test_only_the_civil_holidays_on_sunday_pay_a_twenty_fifth(
    year: int, month: int, level: str, paid: list[str]
) -> None:
    """1/25 of art. 25 A for 25 April, 1 May and 2 June; nothing else."""
    result = _run(year, month, level=level)
    assert _amounts(result, "sunday_holiday_") == [Decimal(v) for v in paid]


@pytest.mark.parametrize(
    ("rest", "paid"),
    [(Weekday.TUESDAY, ["81.33"]), (Weekday.SUNDAY, [])],
    ids=["tuesday-rest-day", "sunday-rest-day"],
)
def test_a_holiday_on_the_compensatory_rest_day_pays_a_twenty_fifth(
    rest: Weekday, paid: list[str]
) -> None:
    """8 December 2026, a Tuesday: paid on a Tuesday rest day only."""
    result = _run(2026, 12, rest=rest)
    assert _amounts(result, "sunday_holiday_") == [Decimal(v) for v in paid]


def test_an_unpaid_day_is_a_weekday_of_the_month() -> None:
    """One day of March 2026: 2033.35 / 22 weekdays."""
    absence = AbsenceEvent(date(2026, 3, 16), Decimal(8), working_days=1)
    deducted = [
        i.amount
        for i in _run(2026, 3, events=(absence,)).pay_items
        if i.item_id.endswith("_evt0")
    ]
    assert deducted == [Decimal("92.43")]


def test_a_partial_month_pays_the_weekdays_worked() -> None:
    """Hired on 16 March 2026: 12 of the 22 weekdays."""
    result = _run(2026, 3, hired=date(2026, 3, 16))
    assert _amounts(result, "base_salary_") == [Decimal("1109.10")]
