"""The premiums of overtime, night and festive work of Federmeccanica.

CCNL 22 November 2025, definitive text: art. 7 (pp. 120-122), the multi-week
schedule of art. 5 (pp. 112-113), the part time of art. 4 (pp. 50-51).  C3 in
September 2026: 2,211.43 and one scatto 29.64, over 173 the hour is 12.954162.
The amounts are of four hours of overtime, or of eight ordinary hours, on
Tuesday 8 September or on Sunday 6 September.  ``units`` is the hours times
the share of the table, so the amount is 12.954162 x ``units``.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid, run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")

_DAY, _SUNDAY = date(2026, 9, 8), date(2026, 9, 6)
_HOUR = Decimal("2241.07") / 173


def _check(event: WorkEvent, units: str, amount: str, **facts: object) -> None:
    """Check that the run pays the amount of the table, worked by hand."""
    by_hand = (_HOUR * Decimal(units)).quantize(Decimal("0.01"), ROUND_HALF_UP)
    assert by_hand == Decimal(amount)
    assert paid(run(9, event, **facts), "_evt0") == by_hand  # type: ignore[arg-type]


@pytest.mark.parametrize(
    ("kind", "shifts", "units", "amount"),
    [
        pytest.param("WEEKDAY", False, "5.10", "66.07", id="a-25-then-30"),
        pytest.param("SATURDAY", False, "5.50", "71.25", id="saturday-25-then-50"),
        pytest.param("NIGHT", False, "6.00", "77.72", id="g-50"),
        pytest.param("NIGHT", True, "5.70", "73.84", id="g-shifts-40-then-45"),
        pytest.param("MULTIWEEK", False, "0.60", "7.77", id="multiweek-15"),
        pytest.param(
            "MULTIWEEK_SATURDAY", False, "1.00", "12.95", id="multiweek-saturday-25"
        ),
        pytest.param("MULTIWEEK_SUDDEN", False, "0.80", "10.36", id="sudden-20"),
        pytest.param(
            "MULTIWEEK_SUDDEN_SATURDAY", False, "1.20", "15.54", id="sudden-saturday-30"
        ),
    ],
)
def test_the_overtime_table(kind: str, shifts: bool, units: str, amount: str) -> None:
    """Rows a) and g), the Saturday of p. 121 and the multi-week hours."""
    event = OvertimeEvent(
        _DAY, Decimal(4), kind=OvertimeKind[kind], in_periodic_shift=shifts
    )
    _check(event, units, amount)


@pytest.mark.parametrize(
    ("before", "units", "amount"),
    [
        pytest.param(0, "0.60", "7.77", id="first-hours"),
        pytest.param(78, "0.76", "9.85", id="across-the-80th"),
        pytest.param(80, "0.92", "11.92", id="past-the-80th"),
    ],
)
def test_the_multiweek_hours_past_the_eightieth(
    before: int, units: str, amount: str
) -> None:
    """15%, and 8% more from the 81st hour of the schedule."""
    event = OvertimeEvent(
        _DAY,
        Decimal(4),
        kind=OvertimeKind.MULTIWEEK,
        multiweek_hours_before=Decimal(before),
    )
    _check(event, units, amount)


@pytest.mark.parametrize(
    ("shifts", "before", "units", "amount"),
    [
        pytest.param(True, 36, "5.10", "66.07", id="shifts-up-to-40"),
        pytest.param(True, 38, "5.26", "68.14", id="shifts-across-40"),
        pytest.param(True, 40, "5.42", "70.21", id="shifts-past-40"),
        pytest.param(False, 44, "5.10", "66.07", id="up-to-48"),
        pytest.param(False, 46, "5.26", "68.14", id="across-48"),
        pytest.param(False, 48, "5.42", "70.21", id="past-48"),
    ],
)
def test_the_exempt_quota(shifts: bool, before: int, units: str, amount: str) -> None:
    """60 employees: 8% more past 40 hours a year on shifts, 48 not on shifts."""
    event = OvertimeEvent(
        _DAY,
        Decimal(4),
        kind=OvertimeKind.WEEKDAY,
        exempt_quota_hours_before=Decimal(before),
        in_periodic_shift=shifts,
    )
    _check(event, units, amount)


@pytest.mark.parametrize(
    ("kind", "before", "units", "amount"),
    [
        pytest.param("SUPPLEMENTARY", 0, "4.40", "57.00", id="supplementary-10"),
        pytest.param("SUPPLEMENTARY", 518, "4.60", "59.59", id="across-the-half"),
        pytest.param("SUPPLEMENTARY", 520, "4.80", "62.18", id="past-the-half-20"),
        pytest.param("ELASTIC_PLACEMENT", 0, "0.40", "5.18", id="moved-10"),
        pytest.param("ELASTIC_INCREASE", 0, "4.60", "59.59", id="added-15"),
    ],
)
def test_the_part_time_hours(kind: str, before: int, units: str, amount: str) -> None:
    """20 hours of 40, 1,040 a year: 10%, and 20% past the half of the year."""
    event = OvertimeEvent(
        _DAY,
        Decimal(4),
        kind=OvertimeKind[kind],
        supplementary_hours_before=Decimal(before) if kind == "SUPPLEMENTARY" else None,
        agreed_annual_hours=Decimal(1040) if kind == "SUPPLEMENTARY" else None,
    )
    _check(event, units, amount, week=(20, 40))


@pytest.mark.parametrize(
    ("event", "units", "amount"),
    [
        pytest.param(
            NightShiftEvent(_DAY, hours=Decimal(8), before_22=True),
            "1.60",
            "20.73",
            id="b-to-22",
        ),
        pytest.param(
            NightShiftEvent(_DAY, hours=Decimal(8)), "2.40", "31.09", id="b-from-22"
        ),
        pytest.param(
            ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.NIGHT),
            "2.00",
            "25.91",
            id="b-shifts-from-22",
        ),
        pytest.param(
            HolidayWorkEvent(_SUNDAY, hours=Decimal(8)), "4.00", "51.82", id="c"
        ),
        pytest.param(
            HolidayWorkEvent(
                _SUNDAY, hours=Decimal(8), kind=HolidayWorkKind.NIGHT_HOLIDAY
            ),
            "4.80",
            "62.18",
            id="h",
        ),
        pytest.param(
            HolidayWorkEvent(
                _SUNDAY, hours=Decimal(8), kind=HolidayWorkKind.NIGHT_HOLIDAY_SHIFT
            ),
            "5.20",
            "67.36",
            id="h-shifts-from-22",
        ),
        pytest.param(
            HolidayWorkEvent(
                _SUNDAY,
                hours=Decimal(8),
                kind=HolidayWorkKind.NIGHT_HOLIDAY_SHIFT_COMPENSATORY_REST,
            ),
            "3.20",
            "41.45",
            id="i-shifts-from-22",
        ),
    ],
)
def test_the_ordinary_night_and_festive_hours(
    event: WorkEvent, units: str, amount: str
) -> None:
    """Rows b), c), h) and i): the premium alone, on eight ordinary hours."""
    _check(event, units, amount, roles=frozenset[str]())
