"""AIOP/ARIS Art. 18: weeks of 28 to 44 hours, high periods of four months."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.leave.flexibility.inputs import FlexibilityWeekEvent
from italian_payroll_engine.leave.flexibility.rules import (
    schedule_decision,
    with_grade_week,
)
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.coverage.models import CCNLWorkRules
    from italian_payroll_engine.leave.flexibility.models import FlexibilityPermits
    from italian_payroll_engine.leave.models import LeaveRules

_DAY = date(2026, 3, 9)


def _work() -> CCNLWorkRules:
    return present(load_ccnl("sanita-privata-aiop-aris").work_rules)


def _flex() -> FlexibilityPermits:
    return present(present(_work().leave_rules).flexibility)


def _week(hours: int, **facts: int) -> FlexibilityWeekEvent:
    return FlexibilityWeekEvent(_DAY, Decimal(hours), **facts)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("week", "excess"),
    [
        (_week(28), 0),
        (_week(44, programme_high_months=4), 8),
        (_week(36, programme_weeks=17), 0),
    ],
)
def test_a_week_within_the_schedule_shows_its_excess(
    week: FlexibilityWeekEvent, excess: int
) -> None:
    """The hours over the normal 36 are the planned excess."""
    assert schedule_decision(week, _flex()) == (
        {
            "normal_weekly_hours": Decimal(36),
            "planned_excess_hours": Decimal(excess),
        },
        [],
    )


@pytest.mark.parametrize(
    ("week", "field", "limit"),
    [
        (_week(27), "hours_worked", "from 28 to 44 hours"),
        (_week(45), "hours_worked", "from 28 to 44 hours"),
        (
            _week(40, programme_high_months=5),
            "programme_high_months",
            "at most 4 months per year",
        ),
        (
            _week(40, programme_weeks=18),
            "programme_weeks",
            "at most 17 full high weeks fit in 4 months",
        ),
    ],
)
def test_a_week_past_a_limit_is_rejected(
    week: FlexibilityWeekEvent, field: str, limit: str
) -> None:
    """The field and the limit of the clause are named."""
    with pytest.raises(InvalidInputError) as error:
        schedule_decision(week, _flex())
    path = f"FlexibilityWeekEvent.{field}"
    assert (error.value.field, error.value.feature) == (path, "leave")
    assert str(error.value).startswith(f"{path}: ")
    assert limit in str(error.value)


def test_a_high_week_without_a_duration_is_provisional() -> None:
    """The four months cannot be checked until the months are stated."""
    _, issues = schedule_decision(_week(37), _flex())
    assert issues == [
        CalculationIssue(
            code="flexibility_high_duration_unstated",
            capability="leave",
            message=(
                "State FlexibilityWeekEvent.programme_high_months to check the "
                "yearly limit of the above-normal schedule"
            ),
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.CONDITION,
            blocks=False,
        )
    ]


def test_without_a_schedule_the_grade_week_does_not_replace_the_normal_week() -> None:
    """Level E works 38 hours, but only a scheduled flexibility reads them."""
    work = _work()
    rules: LeaveRules = present(work.leave_rules).model_copy(
        update={"flexibility": _flex().model_copy(update={"schedule": None})}
    )
    assert with_grade_week(rules, work, "E", _DAY) == rules
