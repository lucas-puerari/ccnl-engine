"""Farmacie private art. 18: overtime at 20%, 30% and 40%, never added up.

CCNL of 7 September 2021, PDF p. 13: 20% past the 40th hour, 30% "nei giorni
festivi", 40% at night; "Le varie maggiorazioni previste dal presente articolo non
sono cumulabili tra loro".  The night of a holiday takes the larger, 40%.

Level 1, March 2026: 45.5474 for four hours in an urban pharmacy, 44.2283 in a
subsidised rural one.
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

pytestmark = [
    pytest.mark.census("farmacie-private-h121"),
    pytest.mark.census("farmacie-rurali-sussidiate-h121"),
]
_K = OvertimeKind
_DAY = date(2026, 3, 12)


def _paid(ccnl: str, kind: OvertimeKind) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id=ccnl,
            level_code="1",
            category=WorkerCategory.IMPIEGATO,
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
    ("ccnl", "kind", "pay"),
    [
        ("farmacie-private-h121", _K.WEEKDAY, "54.66"),
        ("farmacie-private-h121", _K.NIGHT, "63.77"),
        ("farmacie-private-h121", _K.HOLIDAY, "59.21"),
        ("farmacie-private-h121", _K.SUNDAY, "54.66"),
        ("farmacie-private-h121", _K.NIGHT_HOLIDAY, "63.77"),
        ("farmacie-private-h121", _K.NIGHT_SUNDAY, "63.77"),
        ("farmacie-rurali-sussidiate-h121", _K.WEEKDAY, "53.07"),
        ("farmacie-rurali-sussidiate-h121", _K.NIGHT, "61.92"),
        ("farmacie-rurali-sussidiate-h121", _K.HOLIDAY, "57.49"),
        ("farmacie-rurali-sussidiate-h121", _K.SUNDAY, "53.07"),
        ("farmacie-rurali-sussidiate-h121", _K.NIGHT_HOLIDAY, "61.92"),
        ("farmacie-rurali-sussidiate-h121", _K.NIGHT_SUNDAY, "61.92"),
    ],
    ids=[
        "private-weekday",
        "private-night",
        "private-holiday",
        "private-sunday",
        "private-night-holiday",
        "private-night-sunday",
        "rurali-weekday",
        "rurali-night",
        "rurali-holiday",
        "rurali-sunday",
        "rurali-night-holiday",
        "rurali-night-sunday",
    ],
)
def test_overtime_by_kind_of_day(ccnl: str, kind: OvertimeKind, pay: str) -> None:
    """Four hours: 20%, 40% at night, a holiday night too, and 30%."""
    assert _paid(ccnl, kind) == Decimal(pay)
