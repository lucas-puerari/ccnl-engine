"""The room of a month: 2,600 a month at 1/26, one day worked, 2,500 to deduct."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.absence.month.room.models import MonthRoom, StretchQuota
from italian_payroll_engine.absence.month.room.services import last_suspension
from italian_payroll_engine.events import MaternityLeaveEvent, SicknessEpisode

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


def test_a_covered_month_uses_cash_not_a_quota_limit() -> None:
    """Different quota calendars can produce a lower limit despite coverage."""
    room = MonthRoom(Decimal(2600), Decimal(2500), 0, covered=True)
    assert room.after(Decimal(1300), hours=False).left == Decimal(1300)


def test_the_closing_suspension_follows_deduction_order() -> None:
    """Sickness deducts before maternity; two sicknesses deduct in date order."""
    first, middle, change, last = (date(2026, 7, d) for d in (1, 15, 16, 31))
    sick = SicknessEpisode("s", change, last)
    early, late = frozenset({first}), frozenset({change})
    changed = (StretchQuota(first, Decimal(50)),)
    assert last_suspension((), (), ()) is None
    assert last_suspension((sick,), (late,), ()) == 0
    alone = MaternityLeaveEvent(first, middle)
    assert last_suspension((alone,), (early,), ()) is None
    assert last_suspension((sick,), (late,), changed) == 0
    assert (
        last_suspension((MaternityLeaveEvent(first, middle), sick), (early, late), ())
        == 0
    )
    assert (
        last_suspension((sick, SicknessEpisode("e", first, middle)), (late, early), ())
        == 0
    )
