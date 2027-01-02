"""Direct checks of the award year a leaver takes with the last pay."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.compensation.attendance.rules import (
    active_days,
    leaver_year,
)
from italian_payroll_engine.inputs import EmploymentPeriod

_LONG = date(2020, 7, 1)


@pytest.mark.parametrize(
    ("hired", "ended", "first", "days"),
    [
        (_LONG, date(2026, 6, 30), date(2025, 7, 1), 365),
        (_LONG, date(2026, 6, 1), date(2025, 7, 1), 336),
        (_LONG, date(2024, 6, 30), date(2023, 7, 1), 366),
        (_LONG, date(2026, 7, 1), date(2025, 7, 1), 365),
        (_LONG, date(2026, 7, 31), date(2025, 7, 1), 365),
        (_LONG, date(2026, 8, 1), date(2026, 7, 1), 32),
        (_LONG, date(2026, 12, 31), date(2026, 7, 1), 184),
        (_LONG, date(2027, 1, 1), date(2026, 7, 1), 185),
        (date(2025, 9, 10), date(2026, 6, 30), date(2025, 9, 10), 294),
        (date(2026, 6, 30), date(2026, 7, 31), date(2026, 6, 30), 1),
        (date(2026, 7, 1), date(2026, 7, 31), date(2026, 7, 1), 0),
        (date(2026, 7, 2), date(2026, 7, 31), date(2026, 7, 2), 0),
    ],
)
def test_the_year_and_its_days(
    hired: date, ended: date, first: date, days: int
) -> None:
    """The running year, or in July the one just ended, clipped to the hire."""
    period = EmploymentPeriod(hired, ended)
    assert leaver_year(period, ended, 7) == (first, days)


def test_a_year_that_starts_in_january() -> None:
    """In January the year just ended is the whole calendar year before."""
    period = EmploymentPeriod(_LONG, date(2026, 1, 15))
    assert leaver_year(period, date(2026, 1, 15), 1) == (date(2025, 1, 1), 365)


def test_days_of_the_active_months() -> None:
    """From 30 June: one day of June, then the days of July and August."""
    first = date(2026, 6, 30)
    assert active_days(first, 40, None) == 40
    assert active_days(first, 40, frozenset({6})) == 1
    assert active_days(first, 40, frozenset({7})) == 31
    assert active_days(first, 40, frozenset({6, 8})) == 9
    assert active_days(first, 0, frozenset({6})) == 0
