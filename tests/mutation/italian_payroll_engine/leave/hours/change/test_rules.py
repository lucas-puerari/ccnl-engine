"""What a day of ferie is worth in a month whose pay changes inside it.

1,000 a month on one stretch, 2,000 on the other, 1,500 for the month.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.hours.change.rules import ferie_share
from italian_payroll_engine.leave.types import LeaveBucket

_LOW, _MEAN, _HIGH = Decimal(1000), Decimal(1500), Decimal(2000)
_FERIE = LeaveBucket.FERIE


def _account(*ferie: int, permits: int = 0) -> LeaveAccount:
    """Return an account with ``ferie`` twelfths by year, below zero in excess.

    Returns:
        The account, with ``permits`` twelfths of permits in 2026.
    """
    days = [
        LeaveBalance(_FERIE, 2025 + i, Decimal(max(d, 0)), Decimal(max(-d, 0)))
        for i, d in enumerate(ferie)
    ]
    hours = LeaveBalance(LeaveBucket.EX_FESTIVITA, 2026, Decimal(permits), Decimal(0))
    return LeaveAccount((*days, hours))


@pytest.mark.parametrize(
    ("ferie", "closing", "expected"),
    [
        # Left after a reduction: the mean of the month, 1,500 over 1,000.
        ((12,), _LOW, Decimal("1.5")),
        # Left after a rise: the pay in force.
        ((12,), _HIGH, None),
        # In excess after a rise: the lowest pay, 1,000 over 2,000.
        ((-12,), _HIGH, Decimal("0.5")),
        # In excess after a reduction: the pay in force is the lowest.
        ((-12,), _LOW, None),
        # Two years: what counts is what is left of both.
        ((-12, 24), _LOW, Decimal("1.5")),
        ((-24, 12), _HIGH, Decimal("0.5")),
        # A twelfth of a day is left like any other.
        ((1,), _LOW, Decimal("1.5")),
        # Nothing left, nothing in excess.
        ((0,), _HIGH, None),
    ],
    ids=[
        "left-reduced",
        "left-raised",
        "excess-raised",
        "excess-reduced",
        "left-of-two-years",
        "excess-of-two-years",
        "a-twelfth-left",
        "nothing-left",
    ],
)
def test_the_worth_of_a_day(
    ferie: tuple[int, ...], closing: Decimal, expected: Decimal | None
) -> None:
    """In days of the pay in force; nothing when a day is worth just that."""
    share = ferie_share(_account(*ferie), closing, _MEAN, [_LOW, _HIGH])

    assert share == ({} if expected is None else {_FERIE: expected})


def test_the_permits_do_not_count() -> None:
    """Permits left beside ferie in excess: the ferie are still in excess."""
    account = _account(-12, permits=96)

    assert ferie_share(account, _HIGH, _MEAN, [_LOW, _HIGH]) == {_FERIE: Decimal("0.5")}


def test_a_month_of_one_pay() -> None:
    """Without a change a day left and a day in excess are worth the pay."""
    assert ferie_share(_account(-12), _HIGH, _HIGH, []) == {}
