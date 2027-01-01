"""The levels of a CCNL paid by the month whatever the hours: Tabelle D and E."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.working_time.flat_pay.rules import flat_pay_divisor

_CCNL = load_ccnl("lavoro-domestico-non-convivente")


@pytest.mark.parametrize(
    ("level", "hours", "divisor"),
    [("BS_NOTTE", 48, "208.00"), ("PRESENZA_NOTTE", 30, "130.00")],
)
def test_a_flat_level_divides_its_pay_by_its_hours(
    level: str, hours: int, divisor: str
) -> None:
    """48 x 52 / 12 = 208 hours a month, and the ceiling of the level."""
    found = flat_pay_divisor(_CCNL, WeeklyHours(Decimal(hours)), level).parameters

    assert found.flat_pay_max_weekly_hours == hours
    assert [p.value for p in found.hourly_divisor.periods] == [Decimal(divisor)]


def test_a_flat_level_without_hours_keeps_the_divisor() -> None:
    """The ceiling is that of the level even when no hours are stated."""
    found = flat_pay_divisor(_CCNL, None, "CS_NOTTE").parameters

    assert found.flat_pay_max_weekly_hours == 48
    assert found.hourly_divisor == _CCNL.parameters.hourly_divisor


@pytest.mark.parametrize("level", ["BS", "CS_RIPOSI", "unknown"])
def test_the_levels_paid_by_the_hour_are_not_flat(level: str) -> None:
    """The other levels of the same CCNL follow the weekly hours."""
    assert flat_pay_divisor(_CCNL, WeeklyHours(Decimal(20)), level) is _CCNL
