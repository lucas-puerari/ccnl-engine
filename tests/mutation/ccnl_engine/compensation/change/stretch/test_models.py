"""The chain of a day and of the end of a month whose terms change."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.compensation.change.stretch.models import MonthChains
from ccnl_engine.compensation.element.types import MonthlyPayChain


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
