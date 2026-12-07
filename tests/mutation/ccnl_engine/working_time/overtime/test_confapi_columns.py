"""Unionmeccanica-Confapi art. 29 shift column and art. 23 flexibility.

Art. 29 table (CCNL 3 July 2017, p. 101), at EUR 10 an hour:

- night overtime of a turnista: the first two hours of a day at 40%, the
  later ones at 45%: three hours are 3 x 14.00 = 42.00 with the 45% band
  named as not applied (the event carries no hours of the day before it,
  the caller states the multiplier of the third hour); a worker not on
  shifts 3 x 15.00 = 45.00;
- night holiday overtime of a turnista 65%: two hours 2 x 16.50 = 33.00,
  the others 75%: 2 x 17.50 = 35.00.

Art. 23 (p. 94): an hour of a flexible week past 40 takes 15% (20% on
Saturday) of the minimi conglobati over 173; level 5 in March 2026, 2195.87
/ 173 = 12.6929: four hours 4 x 12.6929 x 0.15 = 7.62, on Saturday 10.15.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.event.facade import OvertimeEvent, OvertimeKind
from tests.mutation.ccnl_engine.working_time.overtime.test_policies import (
    _overtime_paid,
    _run,
)

_CONFAPI = "metalmeccanico-confapi"
_NIGHT = OvertimeEvent(
    date(2026, 3, 10), Decimal(3), Decimal(10), kind=OvertimeKind.NIGHT
)
_NIGHT_HOLIDAY = OvertimeEvent(
    date(2026, 3, 10), Decimal(2), Decimal(10), kind=OvertimeKind.NIGHT_HOLIDAY
)


@pytest.mark.parametrize(
    ("event", "shift", "expected"),
    [
        (_NIGHT, True, "42.00"),
        (_NIGHT, False, "45.00"),
        (_NIGHT, None, "45.00"),
        (_NIGHT_HOLIDAY, True, "33.00"),
        (_NIGHT_HOLIDAY, False, "35.00"),
    ],
)
def test_the_shift_column(
    event: OvertimeEvent, shift: bool | None, expected: str
) -> None:
    """The column of the turnisti, the other one when the status is not stated."""
    result = _run(replace(event, in_periodic_shift=shift), _CONFAPI, "5")
    assert _overtime_paid(result) == Decimal(expected)
    tiers = [i.message for i in result.issues if i.code == "overtime_tier_not_applied"]
    assert bool(tiers) is (event is _NIGHT and shift is True)
    assert all("OT_NOTTURNO_TURNI_EXTRA (1.45)" in m for m in tiers)


@pytest.mark.parametrize(
    ("kind", "expected"),
    [
        (OvertimeKind.MULTIWEEK, "7.62"),
        (OvertimeKind.MULTIWEEK_SATURDAY, "10.15"),
    ],
)
def test_the_flexible_hours_take_the_premium_alone(
    kind: OvertimeKind, expected: str
) -> None:
    """Four hours past 40 a week, on the minimi conglobati of level 5."""
    result = _run(
        OvertimeEvent(date(2026, 3, 10), Decimal(4), kind=kind), _CONFAPI, "5"
    )
    assert _overtime_paid(result) == Decimal(expected)
