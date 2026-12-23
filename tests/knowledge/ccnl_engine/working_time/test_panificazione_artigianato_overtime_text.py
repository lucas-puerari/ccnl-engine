"""Panificazione artigianato art. 24 bis: overtime premiums added up to 55%.

CCNL of 6 June 2024, PDF p. 38: overtime 30%, night 50%, holiday 20%, Sunday
75% for the bread staff ("non è cumulabile") and 30% for other goods; "Le altre
maggiorazioni, a qualsiasi titolo corrisposte, non sono cumulabili oltre il
55%".  Night overtime is then 30% and 50%, held at 55%, and a holiday 30% and
20%.  The other reading of the night pays its 50% alone, 65.31.

Level A2, March 2026: 10.8854 an hour, 43.5416 for four hours.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.errors import MissingRequiredFactError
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

_NONE: frozenset[str] = frozenset()
_BREAD = frozenset({"addetto_pane"})
_K = OvertimeKind
_DAY = date(2026, 3, 12)


def _paid(kind: OvertimeKind, roles: frozenset[str] | None) -> Decimal:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="panificazione-artigianato-confartigianato",
            level_code="A2",
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            roles=roles,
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
    ("kind", "roles", "pay"),
    [
        (_K.WEEKDAY, _NONE, "56.60"),
        (_K.NIGHT, _NONE, "67.49"),
        (_K.HOLIDAY, _NONE, "65.31"),
        (_K.NIGHT_HOLIDAY, _NONE, "67.49"),
        (_K.SUNDAY, _NONE, "67.49"),
        (_K.REST_DAY, _NONE, "67.49"),
        (_K.NIGHT_SUNDAY, _NONE, "67.49"),
        (_K.WEEKDAY, _BREAD, "56.60"),
        (_K.SUNDAY, _BREAD, "76.20"),
        (_K.REST_DAY, _BREAD, "76.20"),
        (_K.NIGHT_SUNDAY, _BREAD, "76.20"),
    ],
    ids=[
        "weekday",
        "night",
        "holiday",
        "night-holiday",
        "sunday",
        "rest-day",
        "night-sunday",
        "bread-weekday",
        "bread-sunday",
        "bread-rest-day",
        "bread-night-sunday",
    ],
)
def test_overtime_by_kind_of_day(
    kind: OvertimeKind, roles: frozenset[str], pay: str
) -> None:
    """Four hours at the added premiums, 75% alone for bread on a Sunday."""
    assert _paid(kind, roles) == Decimal(pay)


@pytest.mark.parametrize("kind", [_K.SUNDAY, _K.REST_DAY], ids=["sunday", "rest-day"])
def test_a_sunday_needs_the_roles(kind: OvertimeKind) -> None:
    """The rate depends on the goods the worker makes, so the roles are asked."""
    with pytest.raises(MissingRequiredFactError, match="roles"):
        _paid(kind, None)
