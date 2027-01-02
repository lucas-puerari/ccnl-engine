"""Servizi ambientali, arts. 19, 28 and 32: overtime, night and shift pay.

Consolidated text pp. 80-82 (art. 19), 97 (art. 28) and 104-105 (art. 32
lett. g).  Level B1 (ex 6B), March 2026, hired without any step: 2545.29.
The hour is the monthly over 169 (art. 28 c. 2): 15.060888.

- art. 19 c. 3: 10 daytime hours at 13% (11.3 hours, 170.19), split on the
  75th hour (5 x 1.13 + 5 x 1.20 = 11.65, 175.46), at 20% (12, 180.73),
  split on the 150th (5 x 1.20 + 5 x 1.33 = 12.65, 190.52), at 33% (13.3,
  200.31); 4 hours: night 50% (6, 90.37), festivo 65% (6.6, 99.40), night
  festivo 75% (7, 105.43);
- art. 19 c. 12: 4 ordinary night hours add the 33% alone (1.32, 19.88);
- art. 19 c. 7: 7 hours worked on a festive night, 175% (12.25, 184.50);
- art. 32 lett. g, on the base parametrale: 3.65% with the Sunday rest moved
  (92.903085), 2.45% with it (62.359605), a day 1/22 on three shifts and
  1/26 on four, 10 days: 42.23, 35.73, 28.35 and 23.98.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
    WorkEvent,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("igiene-ambientale-utilitalia")

_DAY = date(2026, 3, 10)


def _added(event: WorkEvent) -> Decimal:
    """Return what one event adds to the March 2026 gross of level B1.

    Returns:
        The difference from the month without the event.
    """
    plain, worked = (
        regular_period(
            ccnl_id="igiene-ambientale-utilitalia",
            level_code="B1",
            month=3,
            events=events,
        )
        for events in ((), (event,))
    )
    return worked.period_gross - plain.period_gross


@pytest.mark.parametrize(
    ("before", "amount"),
    [(0, "170.19"), (70, "175.46"), (75, "180.73"), (145, "190.52"), (200, "200.31")],
    ids=["first_75", "across_75", "next_75", "across_150", "above_150"],
)
def test_daytime_overtime_by_the_yearly_tiers(before: int, amount: str) -> None:
    """Art. 19 c. 3 lett. a: 13%, 20% and 33% by the hours of the year."""
    event = OvertimeEvent(
        _DAY, Decimal(10), yearly_overtime_hours_before=Decimal(before)
    )
    assert _added(event) == Decimal(amount)


@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        (OvertimeKind.NIGHT, "90.37"),
        (OvertimeKind.HOLIDAY, "99.40"),
        (OvertimeKind.NIGHT_HOLIDAY, "105.43"),
    ],
    ids=["night", "festive_day", "festive_night"],
)
def test_night_and_festive_overtime(kind: OvertimeKind, amount: str) -> None:
    """Art. 19 c. 3 lett. b-d: 50%, 65% and 75%."""
    assert _added(OvertimeEvent(_DAY, Decimal(4), kind=kind)) == Decimal(amount)


@pytest.mark.parametrize(
    ("event", "amount"),
    [
        (NightShiftEvent(_DAY, hours=Decimal(4)), "19.88"),
        (
            HolidayWorkEvent(
                _DAY, hours=Decimal(7), kind=HolidayWorkKind.NIGHT_HOLIDAY
            ),
            "184.50",
        ),
    ],
    ids=["ordinary_night", "festive_night"],
)
def test_night_work_within_the_normal_hours(event: WorkEvent, amount: str) -> None:
    """Art. 19 c. 7 and c. 12: 33% on an ordinary night, 175% on a festive one."""
    assert _added(event) == Decimal(amount)


@pytest.mark.parametrize(
    ("service", "amount"),
    [
        ("rotating_three_shifts", "42.23"),
        ("rotating_four_shifts", "35.73"),
        ("rotating_three_shifts_sunday_rest", "28.35"),
        ("rotating_four_shifts_sunday_rest", "23.98"),
    ],
    ids=["moved_three", "moved_four", "sunday_three", "sunday_four"],
)
def test_ten_days_of_rotating_shifts(service: str, amount: str) -> None:
    """Art. 32 lett. g cc. 1-3: the share of the base for each day of shift."""
    event = ShiftWorkEvent(_DAY, kind=ShiftKind.DAY, shifts=10, service=service)
    assert _added(event) == Decimal(amount)
