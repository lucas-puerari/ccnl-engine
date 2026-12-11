"""The day an extra month is paid: the clause, else the day of its month."""

from __future__ import annotations

from datetime import date

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.extra_month.schedule.rules import extra_payment_date

_COMMERCIO = load_ccnl("commercio-confcommercio")
_FEDERMECCANICA = load_ccnl("metalmeccanico-federmeccanica")


@pytest.mark.parametrize(
    ("kind", "month", "expected"),
    [
        # Art. 220 and 221: Christmas Eve and 1 July, whatever the run day.
        ("thirteenth", 12, date(2026, 12, 24)),
        ("fourteenth", 6, date(2026, 7, 1)),
    ],
)
def test_the_clause_day_wins(kind: str, month: int, expected: date) -> None:
    """The CCNL day replaces the day of the payslips."""
    assert extra_payment_date(_COMMERCIO, kind, 2026, month, 10) == expected


@pytest.mark.parametrize(
    ("month", "day", "expected"),
    [
        (12, 16, date(2026, 12, 16)),
        (12, 31, date(2026, 12, 31)),
        # No such day in the month: its last day.
        (6, 31, date(2026, 6, 30)),
        (2, 30, date(2026, 2, 28)),
    ],
)
def test_without_a_clause_the_day_of_the_month(
    month: int, day: int, expected: date
) -> None:
    """Federmeccanica fixes no day: the extra month goes with its payslips."""
    assert (
        extra_payment_date(_FEDERMECCANICA, "thirteenth", 2026, month, day) == expected
    )
