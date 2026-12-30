"""Dated apprenticeship counts at the start and end of competence."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.employment.apprentice.rules import on_month
from italian_payroll_engine.employment.inputs import Apprentice


@pytest.mark.parametrize(
    ("hire_day", "year", "month", "at_start", "extra_at_end"),
    [
        (1, 2027, 1, 12, 0),
        (16, 2025, 12, 0, 0),
        (16, 2026, 1, 0, 0),
        (16, 2026, 2, 0, 1),
        (16, 2026, 12, 10, 1),
        (16, 2027, 1, 11, 1),
        (16, 2027, 2, 12, 1),
        (31, 2026, 2, 0, 1),
        (31, 2026, 3, 1, 1),
    ],
)
def test_dated_balance_advances_on_anniversaries(
    hire_day: int, year: int, month: int, at_start: int, extra_at_end: int
) -> None:
    """Keep prior credit and include a clamped anniversary by month end."""
    contract = Apprentice(5, months_as_of=date(2026, 1, hire_day))
    resolved = on_month(contract, year, month)

    assert resolved.months_elapsed == 5 + at_start
    assert resolved.month_end_advance == extra_at_end
    assert resolved.months_as_of is None
    assert on_month(resolved, year, month) is resolved


@pytest.mark.parametrize(
    ("hire_day", "anchor", "month", "at_start", "extra_at_end"),
    [
        (1, date(2026, 1, 16), 2, 1, 0),
        (16, date(2026, 1, 1), 1, 0, 1),
        (16, date(2026, 1, 1), 2, 1, 1),
        (16, date(2026, 1, 31), 2, 0, 1),
        (31, date(2026, 2, 28), 3, 0, 1),
    ],
)
def test_known_hire_day_controls_progression_from_a_later_balance(
    hire_day: int, anchor: date, month: int, at_start: int, extra_at_end: int
) -> None:
    """The opening balance date does not reset a known hire anniversary."""
    contract = Apprentice(5, months_as_of=anchor)
    resolved = on_month(contract, 2026, month, date(2024, 1, hire_day))

    assert resolved.months_elapsed == 5 + at_start
    assert resolved.month_end_advance == extra_at_end


def test_undated_balance_does_not_advance() -> None:
    """A single payslip with a stated count has no inferred anniversary."""
    contract = Apprentice(12)
    assert on_month(contract, 2027, 1) is contract
    assert contract.month_end_advance == 0
