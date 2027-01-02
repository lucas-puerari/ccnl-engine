"""The full-time week the CCNL supplies to a request without hours."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, Any, cast

import pytest

from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.period.context.request.week.services import (
    with_default_week,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


@dataclass(frozen=True)
class _Request:
    weekly_hours: WeeklyHours | None = None
    full_time_weekly_hours: WeeklyHours | None = None
    employment_period: Any = None
    employer: Any = field(default_factory=lambda: SimpleNamespace(subsector="small"))


def _request(**fields: Any) -> PeriodCalculationRequest:  # noqa: ANN401
    return cast("PeriodCalculationRequest", _Request(**fields))


def _ccnl(default: object) -> CCNL:
    supplements = SimpleNamespace(default_week=default)
    rules = SimpleNamespace(time_supplements=supplements)
    return cast("CCNL", SimpleNamespace(work_rules=rules))


class _Week:
    """Answer 40 hours and keep what it was asked."""

    def __init__(self) -> None:
        self.asked: list[tuple[date | None, str | None]] = []

    def hours_for(self, hired_on: date | None, subsector: str | None) -> Decimal:
        self.asked.append((hired_on, subsector))
        return Decimal(40)


@pytest.mark.parametrize("hired", [None, date(2012, 1, 1)])
def test_an_unstated_week_is_the_one_of_the_ccnl(hired: date | None) -> None:
    """Read for the hire day, when known, and the firm."""
    week = _Week()
    period = None if hired is None else SimpleNamespace(started_on=hired)

    request, defaulted = with_default_week(
        _request(employment_period=period), _ccnl(week)
    )

    assert request.full_time_weekly_hours == WeeklyHours(Decimal(40))
    assert request.weekly_hours is None
    assert defaulted is True
    assert week.asked == [(hired, "small")]


@pytest.mark.parametrize("name", ["weekly_hours", "full_time_weekly_hours"])
def test_stated_hours_are_kept(name: str) -> None:
    """A part time without its full time keeps the missing fact."""
    request = _request(**{name: WeeklyHours(Decimal(24))})

    assert with_default_week(request, _ccnl(_Week())) == (request, False)


@pytest.mark.parametrize(
    "ccnl",
    [
        SimpleNamespace(work_rules=None),
        SimpleNamespace(work_rules=SimpleNamespace(time_supplements=None)),
        _ccnl(None),
    ],
)
def test_a_ccnl_without_the_rule_supplies_nothing(ccnl: object) -> None:
    """No work rules, no time supplements, no default week."""
    request = _request()

    assert with_default_week(request, cast("CCNL", ccnl)) == (request, False)
