"""Anas art. 101: overtime at 30%, 50%, 65% and 85%, with the rateo of the 13th.

CCNL 2025-2027, PDF p. 167: "a. diurno feriale 30%; b. notturno feriale 50%;
c. diurno festivo 65%; d. notturno festivo 85%", on the hour of art. 99 c. 2,
"maggiorata di 1/12 di tredicesima".  Art. 38 c. 3: overtime is that of who has
no indennità di funzione, which art. 105 c. 2 pays to every quadro, A and A1.

Level B1, March 2026: (2,074.84 + 527.76) x 13/12 / 156 = 18.0736 an hour,
72.2944 for four hours.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.inputs import EmploymentPeriod
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.results import PeriodResult
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId
from ccnl_engine.working_time.inputs import OvertimeEvent, OvertimeKind

pytestmark = pytest.mark.census("anas")
_K = OvertimeKind
_DAY = date(2026, 3, 12)


def _paid(kind: OvertimeKind, level: str) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="anas",
            level_code=level,
            category=WorkerCategory.IMPIEGATO
            if level == "B1"
            else WorkerCategory.QUADRO,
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
    ("kind", "level", "pay"),
    [
        (_K.WEEKDAY, "B1", "93.98"),
        (_K.SUNDAY, "B1", "93.98"),
        (_K.NIGHT, "B1", "108.44"),
        (_K.HOLIDAY, "B1", "119.29"),
        (_K.REST_DAY, "B1", "119.29"),
        (_K.NIGHT_HOLIDAY, "B1", "133.74"),
        (_K.WEEKDAY, "A1", "0.00"),
        (_K.NIGHT_HOLIDAY, "A", "0.00"),
    ],
    ids=[
        "weekday",
        "sunday",
        "night",
        "holiday",
        "rest-day",
        "night-holiday",
        "level-A1",
        "level-A",
    ],
)
def test_overtime_by_kind_of_day(kind: OvertimeKind, level: str, pay: str) -> None:
    """Four hours; a Sunday with the rest on another day is a working day."""
    assert _paid(kind, level) == Decimal(pay)
