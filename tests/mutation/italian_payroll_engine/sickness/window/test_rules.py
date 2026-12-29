"""The end of a period of calendar months, art. 2963 c. 5 c.c."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.sickness.window.rules import day_after_months


@pytest.mark.parametrize(
    ("first", "months", "after"),
    [
        (date(2026, 1, 9), 6, date(2026, 7, 9)),
        (date(2026, 3, 31), 5, date(2026, 8, 31)),
        (date(2026, 3, 31), 8, date(2026, 12, 1)),
        (date(2025, 8, 31), 6, date(2026, 3, 1)),
        (date(2028, 1, 29), 1, date(2028, 2, 29)),
        (date(2026, 3, 31), 0, date(2026, 3, 31)),
    ],
    ids=["mid-month", "day-31", "day-30", "february", "leap-year", "none"],
)
def test_a_period_of_months_ends_on_its_day_or_on_the_last_one(
    first: date, months: int, after: date
) -> None:
    """The day after the last one: 30 November for eight months from 31 March."""
    assert day_after_months(first, months) == after
