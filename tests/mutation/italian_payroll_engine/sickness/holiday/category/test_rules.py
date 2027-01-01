"""A holiday in a sickness whose pay goes by the category."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.sickness.day.rules import SickDayKind
from italian_payroll_engine.sickness.holiday.category.rules import (
    holiday_category_issue,
)

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.day.rules import SickDaySegment


@pytest.mark.parametrize(
    ("day", "asked"),
    [(1, False), (2, True), (4, True), (5, False)],
)
def test_a_holiday_on_either_end_of_the_sick_days_is_asked(
    day: int, *, asked: bool
) -> None:
    """Days 2 to 4 are paid below the whole: both ends are in."""
    segment = cast(
        "SickDaySegment",
        SimpleNamespace(
            first=date(2026, 6, 2),
            last=date(2026, 6, 4),
            kind=SickDayKind.INDEMNIFIED,
            worker_rate=Decimal("0.75"),
        ),
    )
    issue = holiday_category_issue("sickness", [date(2026, 6, day)], [segment])
    assert (issue is not None) is asked
