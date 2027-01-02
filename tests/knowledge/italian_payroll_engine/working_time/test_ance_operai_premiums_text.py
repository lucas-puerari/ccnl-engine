"""Edilizia ANCE operai: overtime, night, shifts, holidays, Sunday, Saturday.

Testo coordinato signed on 24 March 2026 (sha256
22363708bbe4eec342bc220466f25fdb58a62564d52349e5f8addc05ffd55f08), PDF pages.
The percentages of art. 19 (p. 21), art. 5 (p. 11) and art. 7 (p. 13) are on
the elements of art. 24 n. 3 (pp. 29-30): paga base di fatto, ex contingenza,
indennità territoriale di settore; the EDR is not one.  From 1 March 2026 the
hour (annex A, p. 110, over 173, or 208 for the row b) is

- level 2: (1,307.31 + 516.43) / 173 = 10.541850
- level 3: (1,452.56 + 519.16) / 173 = 11.397225
- level 4: (1,564.31 + 521.25) / 173 = 12.055260
- custodi, row b): (1,208.48 + 512.87) / 208 = 8.275721

Ten hours of overtime at level 3: 113.97 and 35% by day 153.86, 40% at night
159.56, 55% on a holiday 176.66, 70% on a holiday at night 193.75.  In Napoli
the provincial agreement adds 1.439 an hour: 12.836225 x 1.35 x 10 = 173.29,
and eight night hours 12.836225 x 28% x 8 = 28.75.  The mensa and the trasporto
of Napoli are not in the list and change nothing.

Art. 24 n. 4 counts the 10% of the caposquadra (208.56 at level 4, 1.205549 an
hour) for arts. 17 and 18 alone: his overtime hour is paid with it, the 35% is
not measured on it: 10 x (12.055260 x 1.35 + 1.205549) = 174.80.  Eight hours
on a holiday: 45% of 96.44 is 43.40, the hours with the 10% are 106.09.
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
    TravelAllowanceEvent,
    WorkEvent,
)
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

pytestmark = pytest.mark.census("edilizia-ance")

_DAY = date(2026, 3, 10)
_EIGHT, _TEN = Decimal(8), Decimal(10)


def _paid(worker: str, event: WorkEvent, province: str | None = None) -> Decimal:
    """Return what ``event`` adds to the gross of an operaio in March 2026.

    Returns:
        The gross with it less the gross without.
    """
    who = f"edilizia-ance {worker}"
    plain = building_payslip(who, hours=160, province=province)
    paid = building_payslip(who, hours=160, province=province, events=(event,))
    return paid.period_gross - plain.period_gross


@pytest.mark.parametrize(
    ("kind", "pay"),
    [
        (OvertimeKind.WEEKDAY, "153.86"),
        (OvertimeKind.NIGHT, "159.56"),
        (OvertimeKind.HOLIDAY, "176.66"),
        (OvertimeKind.NIGHT_HOLIDAY, "193.75"),
    ],
)
def test_the_overtime(kind: OvertimeKind, pay: str) -> None:
    """Art. 19 nn. 1, 3, 9 and 11: the hour and 35%, 55%, 40% or 70%."""
    event = OvertimeEvent(event_date=_DAY, hours=_TEN, kind=kind)
    assert _paid("3 operaio", event) == Decimal(pay)


def test_the_territorial_allowance_is_in_the_overtime_hour() -> None:
    """Art. 24 n. 3: the 1.439 an hour of Napoli in the hour and in the 35%."""
    event = OvertimeEvent(event_date=_DAY, hours=_TEN)
    assert _paid("3 operaio", event, "IT-NA") == Decimal("173.29")


def test_the_territorial_allowance_is_in_the_night_premium() -> None:
    """Art. 24 n. 3: 28% of 12.836225 an hour."""
    event = NightShiftEvent(event_date=_DAY, hours=_EIGHT)
    assert _paid("3 operaio", event, "IT-NA") == Decimal("28.75")


def test_the_overtime_of_a_caposquadra() -> None:
    """Art. 24 n. 4: the 10% in the hour, not in the base of the 35%."""
    event = OvertimeEvent(event_date=_DAY, hours=_TEN)
    assert _paid("4 operaio caposquadra", event) == Decimal("174.80")


def test_the_holiday_work_of_a_caposquadra() -> None:
    """Eight hours with the 10%, 106.09, and 45% without it, 43.40."""
    event = HolidayWorkEvent(
        event_date=_DAY, hours=_EIGHT, kind=HolidayWorkKind.HOLIDAY
    )
    assert _paid("4 operaio caposquadra", event) == Decimal("149.49")


@pytest.mark.parametrize(
    ("worker", "pay"),
    [
        ("3 operaio", "25.53"),
        ("3 operaio notturno_continuativo", "14.59"),
        ("D1 operaio guardiano", "5.30"),
    ],
    ids=["28%", "16%_night_only_jobs", "8%_guard"],
)
def test_the_night(worker: str, pay: str) -> None:
    """Art. 19 nn. 4, 7 and 8: eight ordinary hours at night."""
    event = NightShiftEvent(event_date=_DAY, hours=_EIGHT)
    assert _paid(worker, event) == Decimal(pay)


@pytest.mark.parametrize(
    ("kind", "pay"), [(ShiftKind.DAY, "8.21"), (ShiftKind.NIGHT, "10.94")]
)
def test_the_shifts(kind: ShiftKind, pay: str) -> None:
    """Art. 19 nn. 5 and 6: 9% by day and 12% at night in regular shifts."""
    event = ShiftWorkEvent(event_date=_DAY, hours=_EIGHT, kind=kind)
    assert _paid("3 operaio", event) == Decimal(pay)


@pytest.mark.parametrize(
    ("kind", "pay"),
    [(HolidayWorkKind.HOLIDAY, "132.21"), (HolidayWorkKind.NIGHT_HOLIDAY, "136.77")],
)
def test_the_work_on_a_holiday(kind: HolidayWorkKind, pay: str) -> None:
    """Art. 19 nn. 2 and 10: the 91.18 of the hours and 45%, or 50% at night."""
    event = HolidayWorkEvent(event_date=_DAY, hours=_EIGHT, kind=kind)
    assert _paid("3 operaio", event) == Decimal(pay)


@pytest.mark.parametrize(
    ("shift", "pay"), [(False, "6.75"), (True, "0")], ids=["day", "shift"]
)
def test_the_sunday_with_a_rest_on_another_day(*, shift: bool, pay: str) -> None:
    """Arts. 7 and 19 n. 12: 8%, "esclusi i turnisti"."""
    event = HolidayWorkEvent(
        event_date=date(2026, 3, 15),
        hours=_EIGHT,
        kind=HolidayWorkKind.HOLIDAY_COMPENSATORY_REST,
        in_periodic_shift=shift,
    )
    assert _paid("2 operaio", event) == Decimal(pay)


@pytest.mark.parametrize(
    ("worker", "pay"),
    [("3 operaio", "7.29"), ("D1 operaio", "5.30")],
    ids=["level_3", "row_b"],
)
def test_the_saturday_of_a_six_day_week(worker: str, pay: str) -> None:
    """Art. 5: 8% of the hours of the Saturday."""
    event = HolidayWorkEvent(
        event_date=date(2026, 3, 14),
        hours=_EIGHT,
        kind=HolidayWorkKind.SATURDAY_SIXTH_DAY,
    )
    assert _paid(worker, event) == Decimal(pay)


@pytest.mark.parametrize(
    ("worker", "province", "pay"),
    [
        ("3 operaio", None, "9.12"),
        ("3 operaio", "IT-NA", "10.27"),
        ("4 operaio caposquadra", None, "9.64"),
        ("D1 operaio", None, "6.62"),
    ],
    ids=["level_3", "napoli", "caposquadra", "row_b"],
)
def test_the_diaria(worker: str, province: str | None, pay: str) -> None:
    """Art. 21 (p. 24): 10% of the same hour, for eight hours worked away."""
    event = TravelAllowanceEvent(
        _DAY,
        1,
        outside_municipality=True,
        meals_lodging="none",
        overnight=False,
        worked_hours=_EIGHT,
    )
    assert _paid(worker, event, province) == Decimal(pay)


def test_a_day_away_with_the_night_has_no_diaria() -> None:
    """Art. 21: board and lodging are refunded in place of the diaria."""
    event = TravelAllowanceEvent(
        _DAY, 1, outside_municipality=True, meals_lodging="both", overnight=True
    )
    assert _paid("3 operaio", event) == 0


def test_the_overtime_past_250_hours_is_said() -> None:
    """Art. 19 (p. 20): "nei limiti di 250 ore annuali"; the hours are paid still."""
    event = OvertimeEvent(
        event_date=_DAY, hours=_TEN, annual_overtime_hours_before=Decimal(245)
    )
    who = "edilizia-ance 3 operaio"
    result = building_payslip(who, hours=160, events=(event,))
    plain = building_payslip(who, hours=160)

    assert "overtime_annual_limit_passed" in {i.code for i in result.issues}
    assert result.period_gross - plain.period_gross == Decimal("153.86")
