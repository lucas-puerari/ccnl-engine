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

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import InvalidInputError, MissingRequiredFactError
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import (
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
    OvertimeKind,
)

pytestmark = pytest.mark.census("panificazione-artigianato-confartigianato")

_NONE: frozenset[str] = frozenset()
_BREAD = frozenset({"addetto_pane"})
_K = OvertimeKind
_DAY = date(2026, 3, 12)
_SUNDAY = date(2026, 3, 15)


def _paid(
    kind: OvertimeKind | HolidayWorkKind,
    roles: frozenset[str] | None,
    weekly_hours: int = 40,
    worked: int | None = None,
) -> Decimal:
    before = Decimal(worked or weekly_hours)
    event = (
        OvertimeEvent(_DAY, Decimal(4), kind=kind, weekly_hours_before=before)
        if isinstance(kind, OvertimeKind)
        else HolidayWorkEvent(_SUNDAY, hours=Decimal(8), kind=kind)
    )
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
            weekly_hours=WeeklyHours(Decimal(weekly_hours)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
            events=(event,),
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


@pytest.mark.parametrize(
    ("kind", "roles", "pay"),
    [
        (HolidayWorkKind.SUNDAY, _NONE, "26.12"),
        (HolidayWorkKind.SUNDAY, _BREAD, "65.31"),
        (HolidayWorkKind.NIGHT_SUNDAY, _NONE, "47.90"),
        (HolidayWorkKind.NIGHT_SUNDAY, _BREAD, "65.31"),
    ],
    ids=["other-goods", "bread", "night-other-goods", "night-bread"],
)
def test_ordinary_hours_of_a_sunday(
    kind: HolidayWorkKind, roles: frozenset[str], pay: str
) -> None:
    """Eight hours, 87.0832: 30% or 75%, at night 55% or 75%, the premium alone."""
    assert _paid(kind, roles) == Decimal(pay)


@pytest.mark.parametrize(
    "kind",
    [_K.SUNDAY, _K.REST_DAY, HolidayWorkKind.SUNDAY],
    ids=["sunday", "rest-day", "ordinary-sunday"],
)
def test_a_sunday_needs_the_roles(kind: OvertimeKind | HolidayWorkKind) -> None:
    """The rate goes by the goods the worker makes: the run names the role."""
    with pytest.raises(
        (InvalidInputError, MissingRequiredFactError), match="addetto_pane"
    ):
        _paid(kind, None)


def test_a_holiday_worked_at_night() -> None:
    """Eight hours from 21 to 4: 87.0832, and 20% with 50%, held at 55%, 47.90."""
    assert _paid(HolidayWorkKind.NIGHT_HOLIDAY, _NONE) == Decimal("134.98")


@pytest.mark.parametrize(
    ("kind", "pay"),
    [
        pytest.param(_K.SUPPLEMENTARY, "47.90", id="supplementary"),
        pytest.param(_K.ELASTIC_PLACEMENT, "4.35", id="moved"),
        pytest.param(
            _K.ELASTIC_PLACEMENT_SHORT_NOTICE, "6.53", id="moved-short-notice"
        ),
        pytest.param(_K.ELASTIC_INCREASE, "47.90", id="added"),
        pytest.param(
            _K.ELASTIC_INCREASE_SHORT_NOTICE, "50.07", id="added-short-notice"
        ),
    ],
)
def test_the_hours_of_a_part_timer(kind: OvertimeKind, pay: str) -> None:
    """Art. 37, FLAI print pp. 84-86: 10%, and 15% with less than five days of notice.

    Four hours of 30 a week, 43.5416: up to 85% of 40 hours the supplementary ones
    take 10%; an hour moved takes the premium alone, an hour added is paid too.
    """
    assert _paid(kind, _NONE, weekly_hours=30) == Decimal(pay)


@pytest.mark.parametrize(
    ("worked", "pay"),
    [
        pytest.param(30, "47.90", id="within-34"),
        pytest.param(32, "50.07", id="across-34"),
        pytest.param(36, "52.25", id="past-34"),
    ],
)
def test_supplementary_hours_past_85_percent_of_the_week(worked: int, pay: str) -> None:
    """Art. 37, FLAI print p. 85: "una maggiorazione pari al 20%" past 34 hours.

    Four hours at 10.8854: all at 10%; two at 10% and two at 20%; all at 20%.
    """
    paid = _paid(_K.SUPPLEMENTARY, _NONE, weekly_hours=30, worked=worked)

    assert paid == Decimal(pay)
