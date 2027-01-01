"""The weight of the days of leave by the hours they matured at."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.leave.hours.rules import (
    days_gap,
    hours_credited,
    hours_left,
)

_D = Decimal


@pytest.mark.parametrize(
    ("residual", "held", "credited", "ratio", "after"),
    [
        ("10", "8", "2", "0.5", "9"),
        ("0", "0", "2", "0.5", "1"),
        ("-1", "0", "2", "0.5", "0.5"),
        ("-5", "0", "2", "0.5", "0"),
        ("-2", "0", "2", "0.5", "0"),
    ],
)
def test_the_days_credited_first_cover_an_advance(
    residual: str, held: str, credited: str, ratio: str, after: str
) -> None:
    """Only the days left above zero keep the hours of the month."""
    assert hours_credited(_D(residual), _D(held), _D(credited), _D(ratio)) == _D(after)


def test_hours_not_kept_stay_so() -> None:
    """Without a weight, or without the ratio of the month."""
    assert hours_credited(_D(1), None, _D(1), _D(1)) is None
    assert hours_credited(_D(1), _D(1), _D(1), None) is None
    assert hours_left(_D(1), None, _D(1)) is None


@pytest.mark.parametrize(
    ("used", "left"), [("4", "4.5"), ("0", "7.5"), ("10", "0"), ("12", "0")]
)
def test_the_days_taken_have_the_mean_hours(used: str, left: str) -> None:
    """Ten days worth 7.5: four of them leave six, worth 4.5."""
    assert hours_left(_D(10), _D("7.5"), _D(used)) == _D(left)


def test_an_overdrawn_balance_has_no_weight() -> None:
    """Days taken in advance are paid at the hours of their day."""
    assert hours_left(_D(-1), _D(0), _D(2)) == 0
    assert hours_left(_D(0), _D(0), _D(2)) == 0


@pytest.mark.parametrize(
    ("days", "held", "ratio", "floored", "gap"),
    [
        ("10", "7.5", "0.5", False, "5"),
        ("10", "7.5", "1", False, "-2.5"),
        ("10", "7.5", "0.5", True, "5"),
        ("10", "7.5", "1", True, "0"),
    ],
)
def test_the_gap_in_days_of_the_pay_in_force(
    days: str, held: str, ratio: str, gap: str, *, floored: bool
) -> None:
    """Below zero only for days that may be worth less than the pay in force."""
    assert days_gap(_D(days), _D(held), _D(ratio), floored=floored) == _D(gap)


def test_nothing_taken_from_an_empty_balance_weighs_nothing() -> None:
    """No days left and none taken is not a division by zero."""
    assert hours_left(_D(0), _D(0), _D(0)) == 0
