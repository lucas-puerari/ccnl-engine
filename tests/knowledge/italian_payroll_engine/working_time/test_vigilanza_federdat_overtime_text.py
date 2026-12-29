"""Vigilanza FEDERDAT art. 128: overtime at 30%, 35% and 40%.

CCNL of 2026, PDF p. 65: "30% per le ore prestate in giorni feriali"; "35% per
tutte le ore prestate, oltre i limiti dell'orario giornaliero contrattuale, nel
giorno di riposo settimanale con diritto al recupero"; "40% [...] nei giorni di
festività nazionali ed infrasettimanali".  No premium is printed for overtime
at night, which takes the 30% of the weekday.

Level IV, March 2026: 1,338.85 / 173 = 7.7390 an hour, 30.9561 for four hours.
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
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind

pytestmark = pytest.mark.census("vigilanza-privata-federdat-gpg")
_K = OvertimeKind
_DAY = date(2026, 3, 12)


def _paid(kind: OvertimeKind) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="vigilanza-privata-federdat-gpg",
            level_code="IV",
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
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
        (_K.WEEKDAY, "40.24"),
        (_K.SUNDAY, "40.24"),
        (_K.NIGHT, "40.24"),
        (_K.REST_DAY, "41.79"),
        (_K.HOLIDAY, "43.34"),
        (_K.NIGHT_HOLIDAY, "43.34"),
    ],
    ids=[
        "weekday",
        "sunday",
        "night",
        "rest-day",
        "holiday",
        "night-holiday",
    ],
)
def test_overtime_by_kind_of_day(kind: OvertimeKind, pay: str) -> None:
    """Four hours: 30% on a weekday, night too, 35% and 40%."""
    assert _paid(kind) == Decimal(pay)
