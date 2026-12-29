"""The room of a month: 2,600 a month at 1/26, one day worked, 2,500 to deduct."""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.absence.month.room.models import MonthRoom

_ROOM = MonthRoom(Decimal(2600), Decimal(2500), 1, covered=False)


def test_the_days_deducted_leave_the_room() -> None:
    """1,300 of a leave: 1,200 are left, and nothing past the limit."""
    room = _ROOM.after(Decimal(1300), hours=False)
    assert room.left == Decimal(1200)
    assert room.taken == Decimal(1300)
    assert room.by_the_hour == Decimal(0)
    assert room.after(Decimal(1250), hours=False).left == Decimal(0)


def test_hours_come_out_of_the_day_paid() -> None:
    """60 of nursing rest are of the day worked: 2,500 stay, the pay the limit."""
    room = _ROOM.after(Decimal(60), hours=True)
    assert room.left == Decimal(2500)
    assert room.after(Decimal(60), hours=True).left == Decimal(2480)
