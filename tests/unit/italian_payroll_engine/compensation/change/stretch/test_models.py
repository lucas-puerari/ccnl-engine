"""The chain of a day and of the end of a month whose terms change."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.change.stretch.models import MonthChains
from italian_payroll_engine.compensation.element.types import MonthlyPayChain


def _chain(base: int) -> MonthlyPayChain:
    return MonthlyPayChain(Decimal(base), Decimal(0), ())


_MONTH, _FIRST, _SECOND, _THIRD = (_chain(n) for n in (15, 10, 20, 30))
_CHANGED = MonthChains(
    _MONTH,
    _MONTH,
    (
        (date(2026, 11, 1), _FIRST),
        (date(2026, 11, 16), _SECOND),
        (date(2026, 11, 21), _THIRD),
    ),
    tuple(_chain(n) for n in (100, 200, 300)),
)


@pytest.mark.parametrize(
    ("day", "expected"),
    [(1, _FIRST), (15, _FIRST), (16, _SECOND), (20, _SECOND), (21, _THIRD)],
)
def test_the_stretch_that_holds_the_day(day: int, expected: MonthlyPayChain) -> None:
    """A stretch holds the days from its first to the day before the next."""
    assert _CHANGED.on(date(2026, 11, day)) is expected


def test_the_end_of_the_month() -> None:
    """The last stretch, not the mean of the month."""
    assert _CHANGED.closing is _THIRD


def test_a_month_of_one_pay() -> None:
    """Without a change the chain of the month serves the day and the end."""
    whole = MonthChains(_MONTH, _FIRST)

    assert whole.stretches == ()
    assert whole.on(date(2026, 11, 1)) is _MONTH
    assert whole.closing is _MONTH


@pytest.mark.parametrize(
    ("span", "expected"),
    [
        ((2, 15), [(2, 15)]),
        ((16, 16), [(16, 16)]),
        ((21, 30), [(21, 30)]),
        ((15, 16), [(15, 15), (16, 16)]),
        ((14, 23), [(14, 15), (16, 20), (21, 23)]),
    ],
)
def test_the_sides_of_a_span(
    span: tuple[int, int], expected: list[tuple[int, int]]
) -> None:
    """Each stretch holds its own days of the span, in day order."""
    parts = _CHANGED.parts(*(date(2026, 11, d) for d in span))

    assert [(a.day, b.day) for a, b in parts] == expected


@pytest.mark.parametrize(
    ("days", "expected", "position"),
    [
        ((2, 15), ("10", "100"), 0),
        ((16,), ("20", "200"), 1),
        ((21, 30), ("30", "300"), 2),
        ((15, 16), ("15", "150"), 1),
        ((1, 22), ("20", "200"), 2),
        ((1, 2, 3, 16), ("12.5", "125"), 1),
    ],
)
def test_the_pay_of_the_days_of_an_event(
    days: tuple[int, ...], expected: tuple[str, str], position: int
) -> None:
    """In force on the days, else their mean: three at 10 and one at 20, 12.50."""
    found = _CHANGED.over(tuple(date(2026, 11, d) for d in days))

    assert found[0] == position
    assert (found[1].base, found[2].base) == tuple(Decimal(v) for v in expected)


def test_a_day_before_the_month_takes_the_terms_before_the_change() -> None:
    """Alone, and as one of two days: with the 16th the mean of 10 and 20."""
    before = date(2026, 10, 31)

    assert _CHANGED.over((before,)) == _CHANGED.over((date(2026, 11, 1),))
    assert _CHANGED.over((before, date(2026, 11, 16)))[1].base == Decimal(15)


def test_the_hours_weigh_the_full_time_pay_alone() -> None:
    """Three days of four hours and one of eight: 10 and 20 mean 12.50 by day.

    By the hour 100 and 200 mean 140: twelve hours of twenty at the first.
    """
    days = tuple(date(2026, 11, d) for d in (13, 16, 14, 15))

    found = _CHANGED.over(days, tuple(Decimal(h) for h in (4, 8, 4, 4)))

    assert found[0] == 1
    assert (found[1].base, found[2].base) == (Decimal("12.5"), Decimal(140))
