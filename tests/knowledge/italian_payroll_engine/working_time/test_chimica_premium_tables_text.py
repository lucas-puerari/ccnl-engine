"""Chimica: every cell of the two premium tables of art. 9 (PDF pp. 52-53).

"Schema riassuntivo delle maggiorazioni" 1 and 2, text of 19 July 2018, read on
the page images: a row is a kind of work, its two figures are the premium by day
and at night.  D1 in September 2026: the hour is 2,420.26 / 175 = 13.8301.  Overtime
pays the hour and the premium, an ordinary hour the premium alone, a public holiday
the hour too (art. 11, p. 55).

How a cell is sent: overtime is one event, whose figure holds the premium of the
shift (84% is 34 + 50); an ordinary Sunday or holiday on a shift is the shift and
the holiday, two events, and the night of a Sunday or a holiday out of shifts one
event of its own kind, 50% once (art. 9 D, p. 50); the hours of a night shift have
13.50 EUR every eight besides (art. 9 H, p. 50), taken off here for the ordinary
ones and added for the overtime.

READING: point 5 c (p. 49) gives the 46% of the night shift to the 3x7; the table
builds the 96% of the 2x7 on it too, and the night shift of the 2x7 is paid 46%.
READING: the letter H pays "le prestazioni effettivamente svolte" in a night shift
and excludes none, so the overtime at night of a worker on shifts has the amount too.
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
from tests.knowledge.italian_payroll_engine.chimica_cases import month

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_O, _H = OvertimeKind, HolidayWorkKind
_DAY, _BEFORE = date(2026, 9, 10), date(2026, 9, 9)
_HOUR = Decimal("2420.26") / 175
_NO_ROLE: tuple[str, ...] = ()
_PLURI = "orario_pluriperiodale"
#: The two roles of the table "2x5, 2x6, 3x5, 3x6".
_SHIFTS = ("due_turni", "turno_semicontinuo")
_CYCLES = ("turno_3x7", "turno_2x7")
#: The hours worked in the week before each row of the overtime.
_TO_40, _TO_44, _TO_48, _PAST_48 = "37.75", "40", "44", "48"
#: Row, hours before, figure by day, figure at night.
_WEEK = [(_TO_44, 10, 50), (_TO_48, 25, 60), (_PAST_48, 35, 75)]
_FESTIVE = [(_TO_44, 50, 50), (_TO_48, 70, 70), (_PAST_48, 70, 75)]
_FESTIVE_SHIFT = [(_TO_44, 54, 84), (_TO_48, 70, 84), (_PAST_48, 70, 84)]


def _cent(amount: Decimal) -> Decimal:
    return amount.quantize(Decimal("0.01"), ROUND_HALF_UP)


def _gross(events: tuple[WorkEvent, ...], roles: tuple[str, ...]) -> Decimal:
    facts = {"category": "operaio", "roles": frozenset(roles)}
    return month(9, events=events, employment=facts).period_gross


def _added(
    roles: tuple[str, ...], *events: WorkEvent, after: tuple[WorkEvent, ...] = ()
) -> Decimal:
    """Return what ``events`` add to a month that has those of ``after``.

    Returns:
        The gross with them less the gross without.
    """
    return _gross((*after, *events), roles) - _gross(after, roles)


def _overtime(kind: OvertimeKind, before: str | None) -> OvertimeEvent:
    worked = None if before is None else Decimal(before)
    return OvertimeEvent(_DAY, Decimal(2), kind=kind, weekly_hours_before=worked)


def _of_two_hours(premium: int) -> Decimal:
    return _cent(2 * _HOUR * (100 + premium) / 100)


def _on_a_shift(kind: OvertimeKind, premium: int) -> Decimal:
    """Return two hours of a worker on shifts, 13.50 / 8 more an hour at night.

    Returns:
        The hours with their premium, and at night 2 x 1.6875 = 3.38.
    """
    at_night = kind in {_O.NIGHT, _O.NIGHT_HOLIDAY}
    return _of_two_hours(premium) + (Decimal("3.38") if at_night else 0)


def _rows(
    rows: list[tuple[str, int, int]], kinds: tuple[OvertimeKind, OvertimeKind]
) -> list[object]:
    return [
        pytest.param(kind, before, figure, id=f"{kind.value}-{before}")
        for before, *figures in rows
        for kind, figure in zip(kinds, figures, strict=True)
    ]


_PLAIN, _FEST = (_O.WEEKDAY, _O.NIGHT), (_O.HOLIDAY, _O.NIGHT_HOLIDAY)


@pytest.mark.parametrize(
    ("kind", "before", "figure"),
    [
        *_rows([(_TO_40, 5, 50), *_WEEK], _PLAIN),
        *_rows(_FESTIVE, _FEST),
        *_rows(_FESTIVE, (_O.SUNDAY, _O.NIGHT_HOLIDAY))[::2],
    ],
)
def test_the_overtime_of_the_day_workers(
    kind: OvertimeKind, before: str, figure: int
) -> None:
    """Table 1, "orario su base settimanale"."""
    assert _added(_NO_ROLE, _overtime(kind, before)) == _of_two_hours(figure)


@pytest.mark.parametrize(
    ("kind", "before", "figure"),
    [
        *_rows([(_TO_40, 10, 50), *_WEEK], _PLAIN),
        *_rows(_FESTIVE, _FEST),
    ],
)
def test_the_overtime_of_a_multi_period_programme(
    kind: OvertimeKind, before: str, figure: int
) -> None:
    """Table 1, "orario pluriperiodale"."""
    assert _added((_PLURI,), _overtime(kind, before)) == _of_two_hours(figure)


@pytest.mark.parametrize("roles", [(_PLURI,), (_PLURI, "turno_semicontinuo")])
@pytest.mark.parametrize("kind", [_O.MULTIWEEK, _O.MULTIWEEK_SATURDAY])
def test_the_hours_of_the_programme(kind: OvertimeKind, roles: tuple[str, ...]) -> None:
    """Past the 8th of the day or on Saturday, 10% alone: the month pays the hours."""
    assert _added(roles, _overtime(kind, None)) == _cent(2 * _HOUR / 10)


@pytest.mark.parametrize("role", _SHIFTS)
@pytest.mark.parametrize(
    ("kind", "before", "figure"),
    [
        *_rows([(_TO_40, 5, 34), *_WEEK], _PLAIN),
        *_rows(_FESTIVE_SHIFT, _FEST),
        pytest.param(_O.SUNDAY, _TO_44, 54, id="sunday-40"),
        pytest.param(_O.SUNDAY, _TO_48, 70, id="sunday-44"),
    ],
)
def test_the_overtime_of_the_shifts(
    kind: OvertimeKind, before: str, figure: int, role: str
) -> None:
    """Table 2, "lavoratori turnisti (2x5, 2x6, 3x5, 3x6)"."""
    assert _added((role,), _overtime(kind, before)) == _on_a_shift(kind, figure)


@pytest.mark.parametrize("role", _SHIFTS)
@pytest.mark.parametrize(
    ("kind", "before", "figure"),
    [
        *_rows([(_TO_40, 10, 34), *_WEEK], _PLAIN),
        *_rows(_FESTIVE_SHIFT, _FEST),
    ],
)
def test_the_overtime_of_the_shifts_in_a_multi_period_programme(
    kind: OvertimeKind, before: str, figure: int, role: str
) -> None:
    """Table 2, "orario pluriperiodale"."""
    paid = _added((role, _PLURI), _overtime(kind, before))

    assert paid == _on_a_shift(kind, figure)


def test_the_fibre_have_the_same_table() -> None:
    """2,356.26 / 175 = 13.4643: two hours at 184% are 49.55, and 2 x 0.625 = 1.25."""
    facts = {"category": "operaio", "roles": frozenset({"due_turni"})}
    event = _overtime(_O.NIGHT_HOLIDAY, "44")
    paid = month(9, "D1", "fibre", events=(event,), employment=facts)
    plain = month(9, "D1", "fibre", employment=facts)

    assert paid.period_gross - plain.period_gross == Decimal("50.80")


@pytest.mark.parametrize("role", _CYCLES)
@pytest.mark.parametrize(
    ("kind", "earlier", "figure"),
    [
        pytest.param(_O.WEEKDAY, 0, 10, id="day-first-four"),
        pytest.param(_O.WEEKDAY, 4, 25, id="day-next-four"),
        pytest.param(_O.WEEKDAY, 8, 35, id="day-past-eight"),
        pytest.param(_O.NIGHT, 0, 50, id="night-first-four"),
        pytest.param(_O.NIGHT, 4, 60, id="night-next-four"),
        pytest.param(_O.NIGHT, 8, 75, id="night-past-eight"),
        pytest.param(_O.HOLIDAY, 0, 54, id="festive-first-four"),
        pytest.param(_O.HOLIDAY, 4, 70, id="festive-past-four"),
        pytest.param(_O.SUNDAY, 4, 70, id="sunday-past-four"),
        pytest.param(_O.NIGHT_HOLIDAY, 0, 96, id="festive-night-first-four"),
        pytest.param(_O.NIGHT_HOLIDAY, 4, 96, id="festive-night-past-four"),
        pytest.param(_O.NIGHT_HOLIDAY, 8, 96, id="festive-night-past-eight"),
    ],
)
def test_the_overtime_of_the_continuous_cycle(
    kind: OvertimeKind, earlier: int, figure: int, role: str
) -> None:
    """Table 2, "a ciclo continuo (3x7 e 2x7)": the hours added in the week."""
    after = (OvertimeEvent(_BEFORE, Decimal(earlier)),) if earlier else ()

    paid = _added((role,), _overtime(kind, None), after=after)

    assert paid == _on_a_shift(kind, figure)


def _shift(kind: ShiftKind) -> ShiftWorkEvent:
    return ShiftWorkEvent(_DAY, hours=Decimal(8), kind=kind)


def _worked(kind: HolidayWorkKind) -> HolidayWorkEvent:
    return HolidayWorkEvent(_DAY, hours=Decimal(8), kind=kind)


_BY_DAY, _AT_NIGHT = _shift(ShiftKind.DAY), _shift(ShiftKind.NIGHT)
_NIGHT = NightShiftEvent(_DAY, hours=Decimal(8))
_SATURDAY = _worked(_H.SATURDAY_SIXTH_DAY)


@pytest.mark.parametrize(
    ("role", "events", "figure"),
    [
        pytest.param(None, (_SATURDAY,), 10, id="day-worker-saturday"),
        pytest.param(None, (_NIGHT,), 50, id="day-worker-saturday-night"),
        pytest.param(None, (_worked(_H.SUNDAY),), 50, id="day-worker-sunday"),
        pytest.param(None, (_worked(_H.HOLIDAY),), 150, id="day-worker-holiday"),
        pytest.param(
            None, (_worked(_H.NIGHT_SUNDAY),), 50, id="day-worker-sunday-night"
        ),
        pytest.param(
            None, (_worked(_H.NIGHT_HOLIDAY),), 150, id="day-worker-holiday-night"
        ),
        pytest.param(
            None,
            (_worked(_H.NIGHT_HOLIDAY_COMPENSATORY_REST),),
            50,
            id="day-worker-holiday-night-with-a-rest",
        ),
        pytest.param(_PLURI, (_NIGHT,), 50, id="programme-past-8-or-saturday-night"),
        *(
            pytest.param(role, events, figure, id=f"{role}-{name}")
            for role in _SHIFTS
            for name, events, figure in (
                ("day", (_BY_DAY,), 4),
                ("saturday", (_SATURDAY,), 10),
                ("saturday-or-programme-night", (_AT_NIGHT,), 34),
                ("sunday", (_BY_DAY, _worked(_H.SUNDAY)), 54),
                ("sunday-night", (_AT_NIGHT, _worked(_H.SUNDAY)), 84),
                ("holiday", (_BY_DAY, _worked(_H.HOLIDAY)), 154),
                ("holiday-night", (_AT_NIGHT, _worked(_H.HOLIDAY)), 184),
            )
        ),
        *(
            pytest.param(role, events, figure, id=f"{role}-{name}")
            for role, by_day, at_night in (("turno_3x7", 37, 79), ("turno_2x7", 54, 96))
            for name, events, figure in (
                ("night", (_AT_NIGHT,), 46),
                ("sunday", (_BY_DAY, _worked(_H.SUNDAY)), by_day),
                ("sunday-night", (_AT_NIGHT, _worked(_H.SUNDAY)), at_night),
                ("holiday", (_BY_DAY, _worked(_H.HOLIDAY)), 154),
                ("holiday-night", (_AT_NIGHT, _worked(_H.HOLIDAY)), 196),
            )
        ),
    ],
)
def test_the_ordinary_hours(
    role: str | None, events: tuple[WorkEvent, ...], figure: int
) -> None:
    """Eight hours; the two events of an hour are each rounded to the cent."""
    roles = _NO_ROLE if role is None else (role,)
    paid = _added(roles, *events)
    if _AT_NIGHT in events:
        paid -= Decimal("13.50")

    assert abs(paid - _cent(8 * _HOUR * figure / 100)) <= Decimal("0.01") * (
        len(events) - 1
    )
