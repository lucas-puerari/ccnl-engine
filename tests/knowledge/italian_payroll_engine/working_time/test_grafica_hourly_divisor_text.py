"""Grafica: the hourly divisor of operai and impiegati (signed 2021 text).

Parte seconda art. 3 (p. 84): "la conversione degli importi da mensili ad
orari verrà determinata per gli operai dividendo gli importi mensili stessi
per 173."  Parte terza art. 3 (p. 96): "Per il computo della retribuzione
normale oraria si dividerà la retribuzione mensile per 170 (centosettanta),
e per l'orario collegato al turno notturno per 156."

Level D2, March 2026, minimum 1543.15, eight holiday hours at 60%:
operaio 1543.15 / 173 x 0.60 x 8 = 42.82; impiegato 1543.15 / 170 x 0.60
x 8 = 43.57.  The impiegato of the night shift, on its 36-hour week (Parte
prima art. 27, p. 57), divides by 156: 1543.15 / 156 x 0.60 x 8 = 47.48; an
operaio on the same week keeps 173.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.event.facade import HolidayWorkEvent
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("grafica-editoria-aieg")


def _holiday(category: WorkerCategory | None, week: int | None = None) -> Decimal:
    hours = None if week is None else WeeklyHours(Decimal(week))
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 28),
            ccnl_id="grafica-editoria-aieg",
            level_code="D2",
            category=category,
            weekly_hours=hours,
            full_time_weekly_hours=hours,
            opening_state=PeriodState.zero(),
            events=(HolidayWorkEvent(date(2026, 3, 10), hours=Decimal(8)),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "holiday_work" and d.reason_code == "ccnl_supplement_applied"
    )
    assert decision.amount is not None
    return decision.amount


@pytest.mark.parametrize(
    ("category", "amount"),
    [
        (WorkerCategory.OPERAIO, "42.82"),
        (WorkerCategory.IMPIEGATO, "43.57"),
    ],
    ids=["operaio-173", "impiegato-170"],
)
def test_the_hourly_quota_of_the_category(
    category: WorkerCategory, amount: str
) -> None:
    """The operai divide by 173, the impiegati by 170."""
    assert _holiday(category) == Decimal(amount)


@pytest.mark.parametrize(
    ("category", "amount"),
    [
        (WorkerCategory.OPERAIO, "42.82"),
        (WorkerCategory.IMPIEGATO, "47.48"),
    ],
    ids=["operaio-173", "impiegato-156"],
)
def test_the_night_shift_week_of_the_impiegati(
    category: WorkerCategory, amount: str
) -> None:
    """On the 36-hour night-shift week the impiegati divide by 156."""
    assert _holiday(category, 36) == Decimal(amount)


@pytest.mark.parametrize("week", [38, 39, 40])
def test_any_other_week_keeps_the_divisor_of_the_category(week: int) -> None:
    """Parte terza art. 3: 170 whatever the week, but the night shift."""
    assert _holiday(WorkerCategory.IMPIEGATO, week) == Decimal("43.57")
