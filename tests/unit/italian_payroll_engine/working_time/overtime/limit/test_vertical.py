"""Direct tests of the annual and scheduled-day limits for vertical overtime."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import WeeklyHours, WorkPattern
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.overtime.limit.rules import _vertical_notices
from italian_payroll_engine.working_time.overtime.models import _vertical_workdays

_CCNL = "sanita-privata-aiop-aris"
_DAY = date(2026, 3, 10)


def _pattern(*hours: int) -> WorkPattern:
    """Build a weekly work pattern, Monday first.

    Returns:
        The scheduled durations of the week.
    """
    return WorkPattern(weekday_hours=tuple(map(Decimal, hours)))


def test_only_a_stated_vertical_part_time_sets_workdays() -> None:
    """A compressed full time and a spread horizontal week do not qualify."""
    request = PeriodCalculationRequest(
        ccnl_id=_CCNL,
        level_code="A1",
        period_id=PeriodId(year=2026, month=3),
        payment_date=_DAY,
        employer=EmployerProfile(headcount=Headcount(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert _vertical_workdays(request) is None
    assert (
        _vertical_workdays(
            replace(request, work_pattern=WorkPattern(months=frozenset({3})))
        )
        is None
    )
    assert (
        _vertical_workdays(replace(request, work_pattern=_pattern(3, 3, 3, 3, 3, 0, 0)))
        is None
    )
    assert (
        _vertical_workdays(
            replace(request, work_pattern=_pattern(12, 12, 12, 0, 0, 0, 0))
        )
        is None
    )
    vertical = replace(
        request,
        work_pattern=_pattern(6, 6, 6, 0, 0, 0, 0),
        weekly_hours=WeeklyHours(Decimal(18)),
    )
    assert _vertical_workdays(vertical) == frozenset({0, 1, 2})
    seasonal = replace(
        request,
        work_pattern=WorkPattern(
            weekday_hours=tuple(map(Decimal, (12, 12, 12, 0, 0, 0, 0))),
            months=frozenset({3}),
        ),
        weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert _vertical_workdays(seasonal) == frozenset({0, 1, 2})


def test_only_overtime_proper_consumes_the_new_limit() -> None:
    """Supplementary hours have their own rules; overtime uses 50 and weekday."""
    work = load_ccnl(_CCNL).work_rules
    assert work is not None
    assert work.time_supplements is not None
    limits = work.time_supplements.annual_limits
    assert limits is not None
    day = OvertimeEvent(
        _DAY,
        Decimal(2),
        kind=OvertimeKind.WEEKDAY,
        annual_overtime_hours_before=Decimal(49),
    )
    assert not _vertical_notices(
        day, limits.model_copy(update={"vertical_overtime": None}), frozenset({1})
    )
    assert not _vertical_notices(
        replace(day, kind=OvertimeKind.SUPPLEMENTARY), limits, frozenset({1})
    )
    assert {i.code for i in _vertical_notices(day, limits, frozenset({1}))} == {
        "overtime_annual_limit_passed"
    }
    assert {i.code for i in _vertical_notices(day, limits, frozenset({2}))} == {
        "overtime_annual_limit_passed",
        "vertical_overtime_outside_schedule",
    }
