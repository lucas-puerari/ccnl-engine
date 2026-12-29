"""Turismo, the open-air businesses: Titolo XI, 2010 scan pp. 200-201.

Art. 267 c. 1: "Le ore di lavoro svolto dalle ore ventiquattro alle ore sei
verranno retribuite con la retribuzione oraria maggiorata del 25 per cento",
with no exception for the "qualifica notturna" that art. 216 c. 2 (p. 181)
pays 12% in the hotels.  Arts. 270 and 271 (p. 201) set the hotel rates:
overtime 30% by day, holiday work 20% on top of the hours.

The hour of level 4 is 1,660.69 / 172 (small campsites 1,653.98) in March
2026, 1,695.69 / 172 (1,688.98) in December.

- Eight night hours of the role: x 25% = 19.31 (19.23); in a hotel
  x 12% = 9.27 (9.23).
- Two overtime hours: x 2 x 1.30 = 25.10 (25.00).
- Eight hours worked on Christmas: the hours 78.87 (78.56) and 20% of them
  15.77 (15.71).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import (
    MAIN,
    SMALL,
    amount,
    run,
)

_OPEN_AIR = {"subsector": "aria_aperta"}
_NIGHT_ROLE = {"roles": frozenset({"qualifica_notturna"})}
_NO_ROLE: dict[str, frozenset[str]] = {"roles": frozenset()}
_NIGHT = NightShiftEvent(date(2026, 3, 3), hours=Decimal(8))


@pytest.mark.parametrize(
    ("ccnl", "employer", "due"),
    [
        (MAIN, _OPEN_AIR, "19.31"),
        (MAIN, {}, "9.27"),
        (SMALL, _OPEN_AIR, "19.23"),
        (SMALL, {}, "9.23"),
    ],
    ids=[f"{c}-{w}" for c in (MAIN, SMALL) for w in ("open-air", "hotel")],
)
def test_the_night_role_has_the_whole_premium_in_the_open_air(
    ccnl: str, employer: dict[str, str], due: str
) -> None:
    """25% in a campsite, 12% in a hotel."""
    result = run(
        "regular",
        3,
        ccnl=ccnl,
        events=(_NIGHT,),
        employment=_NIGHT_ROLE,
        employer=employer,
    )

    assert amount(result, "_evt0") == Decimal(due)


@pytest.mark.parametrize(
    ("ccnl", "due"), [(MAIN, "25.10"), (SMALL, "25.00")], ids=[MAIN, SMALL]
)
def test_the_overtime_of_the_open_air(ccnl: str, due: str) -> None:
    """Art. 270: 30% by day."""
    overtime = OvertimeEvent(date(2026, 3, 10), Decimal(2))
    result = run("regular", 3, ccnl=ccnl, events=(overtime,), employer=_OPEN_AIR)

    assert amount(result, "_evt0") == Decimal(due)


@pytest.mark.parametrize(
    ("ccnl", "hours", "premium"),
    [(MAIN, "78.87", "15.77"), (SMALL, "78.56", "15.71")],
    ids=[MAIN, SMALL],
)
def test_the_holiday_work_of_the_open_air(ccnl: str, hours: str, premium: str) -> None:
    """Art. 271: the hours and 20% of them."""
    christmas = HolidayWorkEvent(date(2026, 12, 25), hours=Decimal(8))
    result = run(
        "regular",
        12,
        ccnl=ccnl,
        events=(christmas,),
        employment=_NO_ROLE,
        employer=_OPEN_AIR,
    )

    assert amount(result, "_evt0_hours") == Decimal(hours)
    assert amount(result, "_evt0") == Decimal(premium)
