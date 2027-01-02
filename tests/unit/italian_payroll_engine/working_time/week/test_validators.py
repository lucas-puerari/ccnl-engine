"""The notice of an hour priced without the week of the worker."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.run.types import RunKind
from italian_payroll_engine.working_time.inputs import (
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.working_time.week.validators import unstated_week_issue

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_FISM = "scuole-materne-fism"
_ANINSEI = "scuole-private-laiche-aninsei"
_WEEK = WeeklyHours(Decimal(38))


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


def _ctx(
    *events: object,
    level: str = "VI",
    week: Decimal | None = None,
    ccnl_id: str = _FISM,
) -> RunContext:
    request = SimpleNamespace(
        full_time_weekly_hours=week, events=events, level_code=level
    )
    contract = SimpleNamespace(ccnl=load_ccnl(ccnl_id))
    return cast(
        "RunContext",
        SimpleNamespace(request=request, contract=contract, defaulted_week=False),
    )


_DAY = date(2026, 3, 10)
_NIGHT = NightShiftEvent(_DAY, hours=Decimal(2))
_OVERTIME = OvertimeEvent(_DAY, hours=Decimal(2), kind=OvertimeKind.WEEKDAY)


@pytest.mark.parametrize(
    ("level", "weeks"),
    [("V", "35"), ("VI", "32, 35")],
)
def test_an_hour_priced_on_an_unstated_week_is_noticed(level: str, weeks: str) -> None:
    """FISM: level VI may work 32 or 35 hours, level V 35."""
    issue = unstated_week_issue(_ctx(_NIGHT, level=level))

    assert issue is not None
    assert issue.code == "full_time_week_default"
    assert issue.capability == "overtime"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.fact == "full_time_weekly_hours"
    assert issue.blocks is False
    assert issue.message.startswith(
        f"the CCNL sets a normal week of {weeks} hours for some staff of level "
        f"{level}, with an hour of its own"
    )


def test_overtime_without_a_stated_rate_takes_the_hour_too() -> None:
    """The CCNL hour prices it."""
    assert unstated_week_issue(_ctx(_OVERTIME)) is not None


@pytest.mark.parametrize(
    "ctx",
    [
        _ctx(_NIGHT, week=Decimal(35)),
        _ctx(),
        _ctx(NightShiftEvent(_DAY, supplement_amount=Decimal(10))),
        _ctx(
            OvertimeEvent(
                _DAY,
                hours=Decimal(2),
                kind=OvertimeKind.WEEKDAY,
                hourly_rate=Decimal(12),
            )
        ),
        _ctx(_NIGHT, level="I"),
        _ctx(_NIGHT, ccnl_id="metalmeccanico-federmeccanica", level="C3"),
    ],
    ids=[
        "stated-week",
        "nothing-to-price",
        "stated-amount",
        "stated-rate",
        "level-no-week-names",
        "ccnl-without-weeks",
    ],
)
def test_nothing_is_noticed_without_an_unstated_week_to_price(ctx: RunContext) -> None:
    """Each leaves the hour as it is stated or as the level has it."""
    assert unstated_week_issue(ctx) is None


def _defaulted(
    kind: RunKind, *, hire: object = None, week: WeeklyHours | None = _WEEK
) -> RunContext:
    request = SimpleNamespace(full_time_weekly_hours=week, employment_period=hire)
    payment = SimpleNamespace(run_id=SimpleNamespace(kind=kind))
    return cast(
        "RunContext",
        SimpleNamespace(request=request, payment=payment, defaulted_week=True),
    )


@pytest.mark.parametrize("kind", [RunKind.REGULAR, RunKind.TERMINATION])
@pytest.mark.parametrize(
    ("hire", "asked"),
    [
        (object(), ""),
        (None, ", read without the day of the hire (Employment.employment_period)"),
    ],
)
def test_the_week_of_the_ccnl_is_noticed(
    kind: RunKind, hire: object, asked: str
) -> None:
    """The hours taken, and the hire day when it is not stated."""
    issue = unstated_week_issue(_defaulted(kind, hire=hire))

    assert issue is not None
    assert issue.code == "full_time_week_default"
    assert issue.capability == "working_hours"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.fact == "full_time_weekly_hours"
    assert issue.blocks is False
    assert issue.message == (
        "the employment states no weekly hours: the run takes 38 hours, the week "
        f"of the CCNL for the hire and the firm{asked}; the hourly divisor and the "
        "permits follow it; state Employment.full_time_weekly_hours"
    )


@pytest.mark.parametrize(
    ("kind", "week"),
    [(RunKind.THIRTEENTH, _WEEK), (RunKind.FOURTEENTH, _WEEK), (RunKind.REGULAR, None)],
)
def test_a_run_without_hours_has_no_notice(
    kind: RunKind, week: WeeklyHours | None
) -> None:
    """An extra month reads no week."""
    assert unstated_week_issue(_defaulted(kind, week=week)) is None
