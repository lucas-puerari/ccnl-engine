"""Taking ferie that matured at different working hours."""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket

_FERIE = LeaveBucket.FERIE


def test_the_hours_held_follow_the_portions_left_oldest_first() -> None:
    """Two days at full time, then two at half: taking two leaves the half ones.

    They weigh 2 x 0.5 = 1 day (12 twelfths), not half of the 3 held.
    """
    balance = LeaveBalance(
        _FERIE,
        2026,
        Decimal(48),
        Decimal(0),
        hours_twelfths=Decimal(36),
        hours_lots=((Decimal(24), Decimal(1)), (Decimal(24), Decimal("0.5"))),
    )

    left = LeaveAccount((balance,)).taken(_FERIE, 2026, Decimal(2)).balances[0]

    assert left.residual_twelfths == Decimal(24)
    assert left.hours_lots == ((Decimal(24), Decimal("0.5")),)
    assert left.hours_twelfths == Decimal(12)
