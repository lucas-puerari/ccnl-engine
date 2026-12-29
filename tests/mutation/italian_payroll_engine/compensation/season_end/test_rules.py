"""The months of a season, the fractions by their days over 26."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.season_end.rules import season_months

_NONE: frozenset[date] = frozenset()
_26 = Decimal(26)


@pytest.mark.parametrize(
    ("start", "end", "whole", "days"),
    [
        (date(2026, 4, 1), date(2026, 4, 30), 1, 0),
        (date(2026, 4, 1), date(2026, 10, 31), 7, 0),
        (date(2025, 11, 1), date(2026, 1, 31), 3, 0),
        (date(2026, 4, 2), date(2026, 5, 31), 1, 25),
        (date(2026, 4, 1), date(2026, 5, 2), 1, 2),
        (date(2026, 4, 13), date(2026, 4, 18), 0, 6),
        (date(2026, 4, 19), date(2026, 4, 19), 0, 0),
        (date(2025, 12, 31), date(2026, 1, 2), 0, 3),
    ],
    ids=[
        "april",
        "to-october",
        "over-the-year",
        "from-the-second",
        "to-the-second",
        "a-week",
        "a-sunday",
        "new-year",
    ],
)
def test_the_months_and_the_days(start: date, end: date, whole: int, days: int) -> None:
    """A day is one from Monday to Saturday."""
    assert season_months(start, end, _NONE, _26) == whole + Decimal(days) / 26


def test_a_fraction_is_never_more_than_a_month() -> None:
    """2 to 31 July 2026 has 26 working days: over 20 it is one month."""
    start, end = date(2026, 7, 2), date(2026, 7, 31)

    assert season_months(start, end, _NONE, Decimal(20)) == 1
    assert season_months(start, end, _NONE, Decimal(52)) == Decimal("0.5")


def test_the_absences_leave_the_fractions_alone() -> None:
    """A day absent in a whole month changes nothing, in a fraction one day."""
    absent = frozenset({date(2026, 4, 14), date(2026, 5, 5)})
    months = season_months(date(2026, 4, 1), date(2026, 5, 9), absent, _26)

    assert months == 1 + Decimal(7) / 26
