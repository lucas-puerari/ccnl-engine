"""Building crafts: overtime, night, holidays, Saturday, part time, on the text.

CCNL edilizia artigianato, print of 20 May 2025 (PDF 0c6e4b8d8ade...), PDF pages.
March 2026.  Operaio of level 3: 1,426.72 + 517.85 = 1,944.57 / 173 = 11.240289 an
hour; impiegato of level 5: 1,646.04 + 522.91 = 2,168.95 / 173 = 12.537283.  The
EDR is in neither list of elements (arts. 25 and 57).

- Art. 22 (p. 44), operai.  Ten hours, 112.40 and the premium: 35% 151.74, night
  40% 157.36, festive 55% 174.22, festive night 70% 191.08.  Eight ordinary hours,
  89.92: night 28% 25.18, only by night 16% 14.39, guard 8% 7.19, shifts 12% 10.79
  and 14% 12.59, holiday 45% 130.39 and 50% 134.88 with the hours.
- Arts. 10 and 22 n. 12: the Sunday with another rest 8%, 7.19, not for the shifts;
  art. 6 (p. 30): the same 8% on the Saturday of a six-day week.
- Art. 57 (p. 88), impiegati.  Ten hours, 125.37: 169.25, night 47% 184.30, 194.33,
  213.13.  Eight hours, 100.30: night 34% 34.10, in shifts 10% 10.03, holiday
  145.43, at night 150.45.  Art. 47 (p. 84): the Saturday 8%, 8.02.
- Both name the numbers of art. 48 as the text signed on 15 October 2025 gives them
  (CNEL 224212, p. 68: no n. 5, 6 the allowance of the art. 51, 7 the scatti).
  Hired on 1 March 2019, three scatti of 12.55: 2,206.60 / 173, ten hours at 135%
  172.19.  With the 542.24 of the art. 51 the Saturday is 2,711.19 / 173 x 8 x 8%
  = 10.03.
- Art. 97 (pp. 145-146), part time: supplementary and added hours 20%, moved 10%,
  on the elements 1-6, 8 and 9 of art. 48, as the print numbers them.
  With the three scatti 2,206.60 / 173 = 12.754913, ten hours at 120% 153.06 and at
  10% 12.75; with the 173.52 of the cash 165.10, with the 542.24 of the art. 51 190.67.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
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
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("edilizia-artigianato-cna")

_DAY = date(2026, 3, 10)
_EIGHT, _TEN = Decimal(8), Decimal(10)
_OPERAIO, _CLERK, _QUADRO = "3 operaio", "5 impiegato", "7Q quadro"


def _paid(
    worker: str,
    event: WorkEvent,
    weekly: int | None = None,
    *,
    hired: date = date(2025, 5, 1),
) -> Decimal:
    """Return what ``event`` adds to the gross of March 2026.

    Returns:
        The gross with it less the gross without.
    """
    who = f"edilizia-artigianato-cna {worker}"
    hours = None if "operaio" not in worker else 80
    plain = building_payslip(who, hours=hours, weekly=weekly, hired=hired)
    paid = building_payslip(
        who, hours=hours, weekly=weekly, events=(event,), hired=hired
    )
    return paid.period_gross - plain.period_gross


@pytest.mark.parametrize(
    ("worker", "kind", "pay"),
    [
        (_OPERAIO, OvertimeKind.WEEKDAY, "151.74"),
        (_OPERAIO, OvertimeKind.NIGHT, "157.36"),
        (_OPERAIO, OvertimeKind.HOLIDAY, "174.22"),
        (_OPERAIO, OvertimeKind.NIGHT_HOLIDAY, "191.08"),
        (_CLERK, OvertimeKind.WEEKDAY, "169.25"),
        (_CLERK, OvertimeKind.NIGHT, "184.30"),
        (_CLERK, OvertimeKind.HOLIDAY, "194.33"),
        (_CLERK, OvertimeKind.NIGHT_HOLIDAY, "213.13"),
    ],
)
def test_the_overtime(worker: str, kind: OvertimeKind, pay: str) -> None:
    """The hour and 35%, 55%, 70%; at night 40% or, for the impiegati, 47%."""
    event = OvertimeEvent(event_date=_DAY, hours=_TEN, kind=kind)
    assert _paid(worker, event) == Decimal(pay)


@pytest.mark.parametrize(
    ("worker", "pay"),
    [
        (_OPERAIO, "25.18"),
        ("3 operaio notturno_continuativo", "14.39"),
        ("3 operaio guardiano", "5.23"),  # (5.7085 + 2.4643) x 8 x 8%
        (_CLERK, "34.10"),
    ],
    ids=["28%", "16%_night_only_jobs", "8%_guard", "34%_impiegato"],
)
def test_the_night(worker: str, pay: str) -> None:
    """Eight ordinary hours at night: art. 22 nn. 4, 7 and 8; art. 57."""
    event = NightShiftEvent(event_date=_DAY, hours=_EIGHT)
    assert _paid(worker, event) == Decimal(pay)


@pytest.mark.parametrize(
    ("worker", "kind", "pay"),
    [
        (_OPERAIO, ShiftKind.DAY, "10.79"),
        (_OPERAIO, ShiftKind.NIGHT, "12.59"),
        (_CLERK, ShiftKind.NIGHT, "10.03"),
    ],
)
def test_the_shifts(worker: str, kind: ShiftKind, pay: str) -> None:
    """12% by day and 14% at night; 10% at night for the impiegati."""
    event = ShiftWorkEvent(event_date=_DAY, hours=_EIGHT, kind=kind)
    assert _paid(worker, event) == Decimal(pay)


@pytest.mark.parametrize(
    ("worker", "kind", "pay"),
    [
        (_OPERAIO, HolidayWorkKind.HOLIDAY, "130.39"),
        (_OPERAIO, HolidayWorkKind.NIGHT_HOLIDAY, "134.88"),
        (_CLERK, HolidayWorkKind.HOLIDAY, "145.43"),
        (_CLERK, HolidayWorkKind.NIGHT_HOLIDAY, "150.45"),
    ],
)
def test_the_work_on_a_holiday(worker: str, kind: HolidayWorkKind, pay: str) -> None:
    """The hours and 45%, or 50% at night out of the shifts."""
    event = HolidayWorkEvent(_DAY, hours=_EIGHT, kind=kind, in_periodic_shift=False)
    assert _paid(worker, event) == Decimal(pay)


@pytest.mark.parametrize(
    ("shift", "pay"), [(False, "7.19"), (True, "0")], ids=["day", "shift"]
)
def test_the_sunday_with_a_rest_on_another_day(*, shift: bool, pay: str) -> None:
    """Art. 22 n. 12: 8%, "esclusi i turnisti"."""
    event = HolidayWorkEvent(
        date(2026, 3, 15),
        hours=_EIGHT,
        kind=HolidayWorkKind.HOLIDAY_COMPENSATORY_REST,
        in_periodic_shift=shift,
    )
    assert _paid(_OPERAIO, event) == Decimal(pay)


def test_the_rest_moved_without_a_day_of_notice() -> None:
    """Art. 10 (p. 34): 45% of the eight hours worked on the rest day set before."""
    event = HolidayWorkEvent(
        date(2026, 3, 18), hours=_EIGHT, kind=HolidayWorkKind.REST_DAY
    )
    assert _paid(_OPERAIO, event) == Decimal("40.47")


@pytest.mark.parametrize(("worker", "pay"), [(_OPERAIO, "7.19"), (_CLERK, "8.02")])
def test_the_saturday_of_a_six_day_week(worker: str, pay: str) -> None:
    """Arts. 6 and 47: 8% of the hours of the Saturday."""
    event = HolidayWorkEvent(
        date(2026, 3, 14), hours=_EIGHT, kind=HolidayWorkKind.SATURDAY_SIXTH_DAY
    )
    assert _paid(worker, event) == Decimal(pay)


def test_the_saturday_counts_the_allowance_of_the_art_51() -> None:
    """Art. 47 names n. 6 of art. 48: 2,711.19 / 173, eight hours at 8%."""
    event = HolidayWorkEvent(
        date(2026, 3, 14), hours=_EIGHT, kind=HolidayWorkKind.SATURDAY_SIXTH_DAY
    )
    manager = f"{_CLERK} direttivo_senza_limitazione_orario"
    assert _paid(manager, event) == Decimal("10.03")


def test_the_pay_of_a_part_time() -> None:
    """Art. 97 (p. 144): half a week, 823.02 + 261.46 + 5.17, cents rounded up."""
    half = building_payslip(f"edilizia-artigianato-cna {_CLERK}", weekly=20)
    assert half.period_gross == Decimal("1089.65")


@pytest.mark.parametrize(
    ("worker", "kind", "pay"),
    [
        (_OPERAIO, OvertimeKind.SUPPLEMENTARY, "134.88"),
        (_OPERAIO, OvertimeKind.ELASTIC_INCREASE, "134.88"),
        (_OPERAIO, OvertimeKind.ELASTIC_PLACEMENT, "11.24"),
        (_CLERK, OvertimeKind.SUPPLEMENTARY, "150.45"),
        (_CLERK, OvertimeKind.ELASTIC_PLACEMENT, "12.54"),
    ],
)
def test_the_hours_of_a_part_time(worker: str, kind: OvertimeKind, pay: str) -> None:
    """Ten hours on a week of twenty: the hour and 20%, or the 10% alone."""
    event = OvertimeEvent(event_date=_DAY, hours=_TEN, kind=kind)
    posted = _paid(worker, event, weekly=20)
    assert posted - _with_percentages(worker, kind) == Decimal(pay)


@pytest.mark.parametrize(
    ("roles", "kind", "pay"),
    [
        ("", OvertimeKind.SUPPLEMENTARY, "153.06"),
        ("", OvertimeKind.ELASTIC_INCREASE, "153.06"),
        ("", OvertimeKind.ELASTIC_PLACEMENT, "12.75"),
        (
            " cash_handler_with_error_liability",
            OvertimeKind.SUPPLEMENTARY,
            "165.10",
        ),
        (" direttivo_senza_limitazione_orario", OvertimeKind.SUPPLEMENTARY, "190.67"),
        ("", OvertimeKind.WEEKDAY, "172.19"),
    ],
    ids=["supplementary", "added", "moved", "cash", "direttivo", "overtime"],
)
def test_the_elements_of_the_part_time_hour(
    roles: str, kind: OvertimeKind, pay: str
) -> None:
    """Art. 97: the scatti and the arts. 51 and 54; art. 57: the scatti alone."""
    event = OvertimeEvent(event_date=_DAY, hours=_TEN, kind=kind)
    weekly = None if kind is OvertimeKind.WEEKDAY else 20
    served = date(2019, 3, 1)
    assert _paid(f"{_CLERK}{roles}", event, weekly, hired=served) == Decimal(pay)


def _with_percentages(worker: str, kind: OvertimeKind) -> Decimal:
    """Return the 4.95% and 18.5% on the 12 hours a supplementary ten count.

    Returns:
        134.88 at 4.95% and at 18.5%, 6.68 and 24.95, for an operaio alone.
    """
    due = worker == _OPERAIO and kind is OvertimeKind.SUPPLEMENTARY
    return Decimal("31.63") if due else Decimal(0)


def test_a_quadro_has_the_night_of_the_impiegati() -> None:
    """Art. 78: 34% on the hour of level 7, 2,753.35, function allowance out."""
    event = NightShiftEvent(event_date=_DAY, hours=_EIGHT)
    assert _paid("7 impiegato", event) == Decimal("43.29")
    assert _paid(_QUADRO, event) == Decimal("43.29")
