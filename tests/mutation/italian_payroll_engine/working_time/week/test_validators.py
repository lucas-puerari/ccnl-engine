"""The notice of an hour priced without the week of the worker."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
)
from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent

_DAY = date(2026, 3, 10)
_FISM = "scuole-materne-fism"
_ANINSEI = "scuole-private-laiche-aninsei"
_OVERTIME = OvertimeEvent(_DAY, Decimal(2))
_NIGHT = NightShiftEvent(_DAY, hours=Decimal(8))


def _notices(
    *events: WorkEvent, ccnl_id: str = _FISM, level: str = "VI", week: int | None = None
) -> list[CalculationIssue]:
    result = commercio_run(
        *events,
        ccnl_id=ccnl_id,
        level_code=level,
        full_time_weekly_hours=None if week is None else WeeklyHours(Decimal(week)),
    )
    return [i for i in result.issues if i.code == "full_time_week_default"]


def test_the_notice_names_the_fact_and_the_weeks() -> None:
    """FISM art. 56: level VI has staff on 32 and 35 hours."""
    (issue,) = _notices(_OVERTIME)

    assert issue.fact == "full_time_weekly_hours"
    assert issue.capability == "overtime"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.blocks is False
    assert issue.message == (
        "the CCNL sets a normal week of 32, 35 hours for some staff of level VI, "
        "with an hour of its own, and the employment states none: the hour shown "
        "is the one of the general divisor of the CCNL; state "
        "Employment.full_time_weekly_hours"
    )


@pytest.mark.parametrize(
    "event",
    [
        _NIGHT,
        HolidayWorkEvent(_DAY, hours=Decimal(4), kind=HolidayWorkKind.SUNDAY),
        OvertimeEvent(_DAY, Decimal(2), multiplier=Decimal("1.25")),
    ],
    ids=["night", "sunday", "stated-multiplier"],
)
def test_every_priced_hour_has_it(event: WorkEvent) -> None:
    """A premium of the hour, and an overtime whose multiplier alone is stated."""
    assert len(_notices(event)) == 1


def test_no_hour_of_the_ccnl_to_price() -> None:
    """No event, a stated rate or a stated amount: nothing depends on the week."""
    rate = OvertimeEvent(_DAY, Decimal(2), hourly_rate=Decimal(12))
    night = NightShiftEvent(_DAY, supplement_amount=Decimal(20), hours=Decimal(8))

    assert _notices() == []
    assert _notices(rate) == []
    assert _notices(night) == []
    assert len(_notices(rate, _NIGHT)) == 1


def test_a_stated_week_has_none() -> None:
    """37 hours stated are the week of the worker."""
    assert _notices(_OVERTIME, week=37) == []


@pytest.mark.parametrize(
    ("ccnl_id", "level", "notices"),
    [
        (_FISM, "V", 1),
        (_FISM, "IV", 0),
        (_ANINSEI, "II", 1),
        (_ANINSEI, "V", 1),
        (_ANINSEI, "I", 0),
        (_ANINSEI, "VI", 0),
        (_ANINSEI, "VII", 0),
        ("commercio-confcommercio", "4", 0),
        ("gomma-plastica-federazione-gomma-plastica", "F", 0),
    ],
)
def test_the_levels_with_more_than_one_week(
    ccnl_id: str, level: str, notices: int
) -> None:
    """None for one week alone, nor for the 42 and 45 hours of the custodians."""
    assert len(_notices(_OVERTIME, ccnl_id=ccnl_id, level=level)) == notices


@pytest.mark.parametrize("ccnl_id", [_FISM, _ANINSEI])
def test_the_weeks_name_levels_of_the_ccnl(ccnl_id: str) -> None:
    """A level code misspelt would never raise the notice."""
    ccnl = load_ccnl(ccnl_id)
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.time_supplements is not None
    weeks = ccnl.work_rules.time_supplements.week_divisors

    named = {code for week in weeks for code in week.usual_levels}
    assert named
    assert named <= {level.code for level in ccnl.levels}
