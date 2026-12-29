"""The permits of a worker paid the hours of the calendar (Portieri, B4).

An hour is (1,342.34 + 27.68) / 173 = 7.9192: ten hours 79.19.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import DisabilityPermitEvent, LeaveHours
from tests.knowledge.italian_payroll_engine.portieri_cases import item, month

_NINTH = LeaveHours(date(2026, 4, 9), Decimal(2))


def test_a_day_is_its_hours() -> None:
    """Eight hours on the 8th and two on the 9th; no deduction, no day."""
    result = month("B4", 4, DisabilityPermitEvent((date(2026, 4, 8),), (_NINTH,)))

    assert item(result, "2026-04-regular_evt0") == Decimal("79.19")
    assert item(result, "2026-04-regular_evt0_inpshours") == Decimal("79.19")


def test_a_day_without_work_is_refused() -> None:
    """The message names the day and what states the week."""
    with pytest.raises(InvalidInputError) as raised:
        month("B4", 4, DisabilityPermitEvent((date(2026, 4, 11),), ()))

    assert str(raised.value).startswith(
        "DisabilityPermitEvent.days: the worker has no hours on 2026-04-11; state "
        "the days of his week in Employment.full_time_week_days or work_pattern"
    )
    assert raised.value.field == "DisabilityPermitEvent.days"
    assert raised.value.feature == "disability_permits"
