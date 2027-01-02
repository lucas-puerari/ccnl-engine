"""Direct tests of the annual and scheduled-day limits for vertical overtime."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.overtime.limit.rules import (
    _vertical_notices,
    limit_notices,
)

_CCNL = "sanita-privata-aiop-aris"
_DAY = date(2026, 3, 10)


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


@pytest.mark.parametrize(
    ("before", "codes"),
    [
        (49, ()),
        (50, ("overtime_annual_limit_passed",)),
    ],
)
def test_the_fiftieth_hour_is_allowed_but_the_next_is_reported(
    before: int, codes: tuple[str, ...]
) -> None:
    """The scheduled day uses the 50-hour cap, not the general annual maximum."""
    work = load_ccnl(_CCNL).work_rules
    assert work is not None
    assert work.time_supplements is not None
    limits = work.time_supplements.annual_limits
    assert limits is not None
    event = OvertimeEvent(
        _DAY,
        Decimal(1),
        kind=OvertimeKind.WEEKDAY,
        annual_overtime_hours_before=Decimal(before),
    )
    issues = limit_notices(event, limits, vertical_workdays=frozenset({_DAY.weekday()}))
    assert tuple(issue.code for issue in issues) == codes
