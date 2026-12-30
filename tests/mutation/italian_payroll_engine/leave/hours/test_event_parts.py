"""The working times a leave event of the run is taken at."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.services import _event_parts
from italian_payroll_engine.leave.types import LeaveBucket

if TYPE_CHECKING:
    from italian_payroll_engine.leave.models import LeaveRules
    from italian_payroll_engine.period.context.services import RunContext

_FERIE, _ROL = LeaveBucket.FERIE, LeaveBucket.ROL
_WHOLE, _HALF = WeeklyHours(Decimal(40)), WeeklyHours(Decimal(20))


def _context(*, changes: bool, week: int | None, holiday: int | None) -> RunContext:
    segments = (
        MonthSegment(date(2026, 7, 1), "4", _WHOLE),
        MonthSegment(date(2026, 7, 16), "4", _HALF),
    )
    held = {2026: frozenset() if holiday is None else {date(2026, 7, holiday)}}
    return cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(
                month_segments=segments if changes else (),
                weekly_hours=_HALF,
                full_time_weekly_hours=_WHOLE,
                full_time_week_days=week,
            ),
            cp=SimpleNamespace(year=2026),
            repo=SimpleNamespace(
                load_national_holidays=lambda: SimpleNamespace(in_year=held.__getitem__)
            ),
        ),
    )


@pytest.mark.parametrize(
    ("bucket", "agreed", "week", "holiday", "parts"),
    [
        (_FERIE, 6, 5, None, (("5", "1"), ("5", "0.5"))),
        (_FERIE, None, 6, None, (("5", "1"), ("5", "0.5"))),
        (_FERIE, None, None, None, (("4", "1"), ("6", "0.5"))),
        (_FERIE, 6, 5, 13, (("4", "1"), ("6", "0.5"))),
        (_ROL, 6, 5, None, (("10", "1"),)),
        (LeaveBucket.EX_FESTIVITA, 6, 5, None, (("10", "1"),)),
    ],
)
def test_the_leave_week_places_the_days_around_the_change(
    bucket: LeaveBucket,
    agreed: int | None,
    week: int | None,
    holiday: int | None,
    parts: tuple[tuple[str, str], ...],
) -> None:
    """Ten units from Friday 10 July, half time from Thursday the 16th."""
    rules = cast("LeaveRules", SimpleNamespace(ferie_week_days=agreed))
    event = LeaveTakenEvent(date(2026, 7, 10), bucket, Decimal(10))
    ctx = _context(changes=True, week=week, holiday=holiday)
    assert _event_parts(ctx, rules, event) == tuple(
        (Decimal(size), Decimal(ratio)) for size, ratio in parts
    )


def test_without_rules_the_week_is_the_full_time_one() -> None:
    """No leave clause: six days a week, five of them before the change."""
    event = LeaveTakenEvent(date(2026, 7, 10), _FERIE, Decimal(10))
    ctx = _context(changes=True, week=6, holiday=None)
    assert _event_parts(ctx, None, event) == (
        (Decimal(5), Decimal(1)),
        (Decimal(5), Decimal("0.5")),
    )


def test_a_month_of_one_working_time_is_not_split() -> None:
    """The whole event is taken at the hours of the month."""
    event = LeaveTakenEvent(date(2026, 7, 10), _FERIE, Decimal(10))
    ctx = _context(changes=False, week=5, holiday=None)
    assert _event_parts(ctx, None, event) == ((Decimal(10), Decimal("0.5")),)
