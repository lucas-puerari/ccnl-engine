"""Unionchimica arts. 19 and 24, Chimica - Concia (2009, pp. 148, 160).

Art. 24: "La retribuzione oraria si ottiene dividendo la retribuzione
mensile per 175.  La retribuzione giornaliera si ottiene dividendo la
retribuzione mensile per 25"; the unworked hours are deducted at
"retribuzione mensile / ore lavorative del mese", the hours of the whole
company schedule "come se non vi fossero state assenze di alcun genere".

Art. 19: a holiday on a Sunday pays "l'importo dell'intera retribuzione
giornaliera".  Level C operaio, monthly 2033.35: All Saints on Sunday
1 November 2026 pays 2033.35 / 25 = 81.33; one unpaid day in March 2026
(22 weekdays) deducts 2033.35 / 22 = 92.43.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.event.facade import AbsenceEvent
from ccnl_engine.inputs import EmploymentPeriod
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.results import PeriodResult
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

_ID = "chimica-affini-pmi-unionchimica"


def _run(month: int, events: tuple[AbsenceEvent, ...] = ()) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=month),
            payment_date=date(2026, month, 27),
            ccnl_id=_ID,
            level_code="C",
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=events,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def test_the_hourly_pay_is_a_hundred_and_seventy_fifth() -> None:
    """The monthly pay over 175."""
    divisor = load_ccnl(_ID).parameters.hourly_divisor
    assert divisor.value_at(date(2026, 6, 1)) == Decimal(175)


def test_a_holiday_on_sunday_pays_a_twenty_fifth() -> None:
    """All Saints 2026 falls on a Sunday: 2033.35 / 25."""
    paid = [
        i.amount for i in _run(11).pay_items if i.item_id.startswith("sunday_holiday_")
    ]
    assert paid == [Decimal("81.33")]


def test_an_unpaid_day_is_a_weekday_of_the_month() -> None:
    """One day of March 2026: 2033.35 / 22 weekdays."""
    absence = AbsenceEvent(date(2026, 3, 16), Decimal(8), working_days=1)
    deducted = [
        i.amount for i in _run(3, (absence,)).pay_items if i.item_id.endswith("_evt0")
    ]
    assert deducted == [Decimal("92.43")]
