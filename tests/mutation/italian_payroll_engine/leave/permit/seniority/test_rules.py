"""Permit hours by length of service: tiers, dates and unknown service."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.leave.permit.seniority.rules import (
    SeniorityHours,
    seniority_hours,
)

_FROM, _UNTIL = date(2027, 1, 1), date(2029, 1, 1)
_TIERS = (
    SeniorityHours(
        service_months_min=216, hours=Decimal(40), valid_from=_FROM, valid_until=_UNTIL
    ),
    SeniorityHours(service_months_min=120, hours=Decimal(8), valid_from=_FROM),
)


@pytest.mark.parametrize(
    ("months", "day", "hours"),
    [
        pytest.param(119, _FROM, 0, id="below"),
        pytest.param(120, _FROM, 8, id="first"),
        pytest.param(215, _FROM, 8, id="before-second"),
        pytest.param(216, _FROM, 40, id="second-replaces-first"),
        pytest.param(216, date(2026, 12, 31), 0, id="day-before"),
        pytest.param(216, date(2028, 12, 31), 40, id="last-day"),
        pytest.param(216, _UNTIL, 8, id="ended"),
    ],
)
def test_the_highest_tier_in_force_applies(months: int, day: date, hours: int) -> None:
    """The tiers do not add up, and each has its own dates."""
    assert seniority_hours(_TIERS, months, day) == (Decimal(hours), True)


def test_an_unknown_service_is_inexact_only_with_a_tier_in_force() -> None:
    """No hours are added; before 2027 nothing depends on the service."""
    assert seniority_hours(_TIERS, None, _FROM) == (Decimal(0), False)
    assert seniority_hours(_TIERS, None, date(2026, 12, 31)) == (Decimal(0), True)
    assert seniority_hours((), None, _FROM) == (Decimal(0), True)
