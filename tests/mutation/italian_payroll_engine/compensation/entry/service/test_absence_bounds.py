"""Boundary dates and fractional days of effective service lost."""

from __future__ import annotations

from datetime import date
from decimal import Decimal, localcontext

import pytest

from italian_payroll_engine.compensation.entry.service.rules import Absences


@pytest.mark.parametrize("partial", [False, True])
def test_absence_range_counts_the_start_but_not_the_end(*, partial: bool) -> None:
    """The hire day counts; a day on the unextended end does not."""
    first, last = date(2025, 8, 1), date(2026, 8, 1)
    absent = (
        Absences(hours=((first, Decimal(8)), (last, Decimal(8))))
        if partial
        else Absences(days=frozenset({first, last}))
    )
    assert absent.before(first, last) == 1


def test_absence_conversion_floors_before_any_division_rounding() -> None:
    """16 hours at 8.0001 per day are one whole day, not two."""
    start, end = date(2025, 8, 1), date(2026, 8, 1)
    absent = Absences(hours=((start, Decimal(16)),), daily_hours=Decimal("8.0001"))
    with localcontext(prec=4):
        assert absent.before(start, end) == 1
