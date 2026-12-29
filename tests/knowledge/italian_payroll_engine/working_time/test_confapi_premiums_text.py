"""The premiums of overtime, night and festive work of Unionmeccanica-Confapi.

CCNL of 3 July 2017: art. 29, table of p. 101 and hours bank of p. 102; art.
23 (p. 94), the flexible week.  Level 5 in September 2026: 2,245.87, one
scatto 29.64 and the EDR 10.33, 2,285.84, over 173 the hour is 13.212948.  The
amounts are of four hours of overtime, or of eight ordinary hours.  ``units``
is the hours times the share of the table, so the amount is 13.212948 x
``units``; the flexible week is on the minimo alone, 2,245.87 / 173 =
12.981908.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    LeaveBucket,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
)
from tests.knowledge.italian_payroll_engine.confapi_cases import run
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("metalmeccanico-confapi")

_DAY, _SUNDAY = date(2026, 9, 8), date(2026, 9, 6)
_HOUR, _MINIMO = Decimal("2285.84") / 173, Decimal("2245.87") / 173


def _by_hand(units: str, amount: str, hour: Decimal = _HOUR) -> Decimal:
    value = (hour * Decimal(units)).quantize(Decimal("0.01"), ROUND_HALF_UP)
    assert value == Decimal(amount)
    return value


@pytest.mark.parametrize(
    ("kind", "shifts", "units", "amount"),
    [
        pytest.param("WEEKDAY", False, "4.80", "63.42", id="a-20"),
        pytest.param("NIGHT", False, "6.00", "79.28", id="g-50"),
        pytest.param("NIGHT", True, "5.70", "75.31", id="g-shifts-40-then-45"),
        pytest.param("HOLIDAY", False, "6.20", "81.92", id="e-55"),
        pytest.param("REST_DAY", False, "6.20", "81.92", id="rest-day-55"),
        pytest.param("HOLIDAY_COMPENSATORY_REST", False, "5.40", "71.35", id="f-35"),
        pytest.param("NIGHT_HOLIDAY", False, "7.00", "92.49", id="l-75"),
        pytest.param("NIGHT_HOLIDAY", True, "6.60", "87.21", id="l-shifts-65"),
        pytest.param(
            "NIGHT_HOLIDAY_COMPENSATORY_REST", False, "6.20", "81.92", id="m-55"
        ),
        pytest.param(
            "NIGHT_HOLIDAY_COMPENSATORY_REST", True, "6.00", "79.28", id="m-shifts-50"
        ),
    ],
)
def test_the_overtime_table(kind: str, shifts: bool, units: str, amount: str) -> None:
    """Rows a), e), f), g), l) and m); a moved day of rest is festive (p. 103)."""
    event = OvertimeEvent(
        _DAY, Decimal(4), kind=OvertimeKind[kind], in_periodic_shift=shifts
    )
    assert paid(run(9, event), "_evt0") == _by_hand(units, amount)


@pytest.mark.parametrize(
    ("kind", "units", "amount"),
    [
        pytest.param("MULTIWEEK", "0.60", "7.79", id="weekday-15"),
        pytest.param("MULTIWEEK_SATURDAY", "0.80", "10.39", id="saturday-20"),
    ],
)
def test_the_hours_of_a_flexible_week(kind: str, units: str, amount: str) -> None:
    """Art. 23: the premium alone, on the minimo; the month's pay is unchanged."""
    event = OvertimeEvent(_DAY, Decimal(4), kind=OvertimeKind[kind])
    assert paid(run(9, event), "_evt0") == _by_hand(units, amount, _MINIMO)


def test_the_hours_put_in_the_bank() -> None:
    """Art. 29 p. 2: half the premium now, 10%, and the four hours at rest.

    The permits of a month are 104 / 12 = 8.67 hours, with the four 12.67.
    """
    event = OvertimeEvent(_DAY, Decimal(4), kind=OvertimeKind.WEEKDAY, banked=True)
    result = run(9, event)
    (rest,) = (b for b in result.leave_balances if b.bucket is LeaveBucket.ROL)
    assert paid(result, "_evt0") == _by_hand("0.40", "5.29")
    assert rest.accrued_twelfths == Decimal(104) + 4 * 12


@pytest.mark.parametrize(
    ("event", "shifts", "units", "amount"),
    [
        pytest.param(
            NightShiftEvent(_DAY, hours=Decimal(8), before_22=True),
            False,
            "2.00",
            "26.43",
            id="b-to-22",
        ),
        pytest.param(
            NightShiftEvent(_DAY, hours=Decimal(8), before_22=True),
            True,
            "2.00",
            "26.43",
            id="b-shifts-to-22",
        ),
        pytest.param(
            NightShiftEvent(_DAY, hours=Decimal(8)),
            False,
            "2.80",
            "37.00",
            id="b-from-22",
        ),
        pytest.param(
            NightShiftEvent(_DAY, hours=Decimal(8)),
            True,
            "2.00",
            "26.43",
            id="b-shifts-from-22",
        ),
        pytest.param(
            ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.NIGHT),
            True,
            "2.00",
            "26.43",
            id="b-shift-event",
        ),
        pytest.param(
            HolidayWorkEvent(_SUNDAY, hours=Decimal(8)),
            False,
            "4.40",
            "58.14",
            id="c",
        ),
        pytest.param(
            HolidayWorkEvent(
                _SUNDAY,
                hours=Decimal(8),
                kind=HolidayWorkKind.HOLIDAY_COMPENSATORY_REST,
            ),
            False,
            "0.80",
            "10.57",
            id="d",
        ),
        pytest.param(
            HolidayWorkEvent(
                _SUNDAY, hours=Decimal(8), kind=HolidayWorkKind.NIGHT_HOLIDAY
            ),
            False,
            "4.80",
            "63.42",
            id="h",
        ),
        pytest.param(
            HolidayWorkEvent(
                _SUNDAY, hours=Decimal(8), kind=HolidayWorkKind.NIGHT_HOLIDAY
            ),
            True,
            "4.40",
            "58.14",
            id="h-shifts",
        ),
        pytest.param(
            HolidayWorkEvent(
                _SUNDAY,
                hours=Decimal(8),
                kind=HolidayWorkKind.NIGHT_HOLIDAY_COMPENSATORY_REST,
            ),
            False,
            "2.80",
            "37.00",
            id="i",
        ),
        pytest.param(
            HolidayWorkEvent(
                _SUNDAY,
                hours=Decimal(8),
                kind=HolidayWorkKind.NIGHT_HOLIDAY_COMPENSATORY_REST,
            ),
            True,
            "2.40",
            "31.71",
            id="i-shifts",
        ),
    ],
)
def test_the_ordinary_night_and_festive_hours(
    event: WorkEvent, shifts: bool, units: str, amount: str
) -> None:
    """Rows b), c), d), h) and i): the premium alone, on eight ordinary hours."""
    roles = frozenset({"turnista"}) if shifts else frozenset[str]()
    assert paid(run(9, event, roles=roles), "_evt0") == _by_hand(units, amount)


def test_a_public_holiday_worked_is_paid_with_its_hours() -> None:
    """2 June 2026, a Tuesday: the day is in the month and its hours are due too.

    L. 260/1949 art. 5 c. 3: the pay of the hours worked on top of the month,
    with the 55% of row c): 13.212948 x 8 x 1.55 = 163.84.
    """
    event = HolidayWorkEvent(date(2026, 6, 2), hours=Decimal(8))
    result = run(6, event, roles=frozenset())
    earned = sum(
        (i.amount for i in result.pay_items if "_evt0" in i.item_id), Decimal(0)
    )
    assert earned == _by_hand("12.40", "163.84")
