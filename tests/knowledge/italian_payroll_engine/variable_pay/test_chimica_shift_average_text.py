"""Chimica art. 10: the average shift premium on the days not worked.

Text of 19 July 2018, PDF p. 54: the premiums of art. 9 point 5 "saranno
computate nella retribuzione agli effetti delle festività, delle ferie fruite,
del trattamento di malattia e infortunio sulla base della maggiorazione media
relativa al ciclo completo dei turni", and in the tredicesima.  Art. 9 point 5
(p. 49): 4% by day, 34% by night, 46% by night on the 3x7.

- An even cycle: 3x7 (4 + 4 + 46) / 3 = 18%, 3x5 and 3x6 (4 + 4 + 34) / 3 = 14%,
  two shifts by day 4%.
- D1, 2,420.26: 435.65, 338.84 and 96.81 a month; A1, 3,338.48 without the
  EAR: 600.93; Fibre 2,356.26: 424.13.
- A day of ferie is 8 of the 175 hours (arts. 8 E and 16): 435.6468 / 21.875 =
  19.9153, five 99.58, twenty 398.31.  Half time: 49.79 for five.
- Ten days ill, 80 hours: 435.6468 x 80 / 175 = 199.15, 199.16 in the two items
  of the waiting days and of the others.  Injured on 7 September: from the 8th
  nine days, 179.24.
- TFR (art. 42, p. 98): "indennità di turno [...] anche nei casi di assenza dal
  lavoro previsti dal comma 3 dell'art. 2120 c.c.": 199.15 / 13.5 less 0.50% of
  the contributions on 199 or 200 euros, 13.75; injury 179.24 / 13.5 - 0.90 =
  12.38; a month of maternity 435.65 / 13.5 less 0.50% on 435 euros, 30.10.
  Five days of compulsory paternity (D.Lgs. 151/2001 art. 29 c. 1) or of gender-violence
  leave (D.Lgs. 80/2015 art. 24): 435.65 x 40 / 175 = 99.58 of base.
- A holiday on a Sunday of the 2x5: (2,420.26 + 96.81) / 25 = 100.68.

Abrasivi (chapter XVI, art. 9, p. 213), 2,166.50: the tredicesima holds "un
terzo" of the 45% of the night of the continuous cycle, 15%, 324.98; the 1.5% of
two shifts is in the ferie, not in the tredicesima: 32.4975 / 21.625 = 1.50 a
day, 7.51 for five.  The premiums of the 3x5 are in neither.  Lubrificanti e GPL:
chapter XVII replaces the article (p. 54, footnote 1), see
test_chimica_lubrificanti_shift_text.py.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    GenderViolenceLeaveEvent,
    HolidayWorkEvent,
    HolidayWorkKind,
    InpsSicknessBase,
    LeaveTakenEvent,
    MaternityLeaveEvent,
    PaternityLeaveEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.chimica_cases import month
from tests.knowledge.italian_payroll_engine.turismo_cases import amount

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_CYCLE = "turno_3x7"
_WEEK = tuple(date(2026, 9, day) for day in range(7, 12))
_THREE = "turno_semicontinuo"
_TWO = "due_turni"
_SICK = SicknessEpisode("s", date(2026, 9, 7), date(2026, 9, 20), has_dependants=True)


def _pair(
    number: int,
    role: str,
    level: str = "D1",
    sector: str | None = None,
    **facts: Any,  # noqa: ANN401
) -> tuple[PeriodResult, PeriodResult]:
    """Return the run of the shift worker and that of the same day worker.

    Returns:
        The two payroll results.
    """
    worker = facts.pop("employment", {})
    shifts = {**worker, "roles": frozenset({role})}
    return (
        month(number, level, sector, employment=shifts, **facts),
        month(number, level, sector, employment=worker, **facts),
    )


def _more(
    number: int,
    role: str,
    level: str = "D1",
    sector: str | None = None,
    **facts: Any,  # noqa: ANN401
) -> Decimal:
    """Return what the shifts add to the gross of a month.

    Returns:
        The gross of the shift worker less that of the day worker.
    """
    shifts, day = _pair(number, role, level, sector, **facts)
    return shifts.period_gross - day.period_gross


def _base(result: PeriodResult) -> Decimal:
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    return Decimal(str(decision.inputs["base"]))


def _tfr(result: PeriodResult) -> Decimal:
    return amount(result, "tfr_2026-09-regular")


def _ferie(days: int) -> LeaveTakenEvent:
    return LeaveTakenEvent(date(2026, 9, 7), LeaveBucket.FERIE, Decimal(days))


@pytest.mark.parametrize(
    ("level", "sector", "role", "average"),
    [
        pytest.param("D1", None, _CYCLE, "435.65", id="3x7"),
        pytest.param("D1", None, _THREE, "338.84", id="3x5"),
        pytest.param("D1", None, "turno_2x7", "96.81", id="2x7"),
        pytest.param("D1", None, _TWO, "96.81", id="2x5"),
        pytest.param("A1", None, _CYCLE, "600.93", id="without-the-ear"),
        pytest.param("D1", "fibre", _CYCLE, "424.13", id="fibre"),
        pytest.param("D1", "abrasivi", _CYCLE, "324.98", id="abrasivi-3x7"),
        pytest.param("D1", "abrasivi", _THREE, "0", id="abrasivi-3x5"),
        pytest.param("D1", "abrasivi", _TWO, "0", id="abrasivi-2x5"),
    ],
)
def test_the_tredicesima_holds_the_average(
    level: str, sector: str | None, role: str, average: str
) -> None:
    """December: a year on shifts, twelve twelfths of the average."""
    more = _more(12, role, level, sector, kind="thirteenth")

    assert more == Decimal(average)


def test_the_twelfths_of_a_year_not_complete() -> None:
    """Hired on 1 July 2026: 435.65 x 6 / 12 = 217.825."""
    more = _more(12, _CYCLE, kind="thirteenth", hired=date(2026, 7, 1))

    assert more == Decimal("217.83")


@pytest.mark.parametrize(
    ("hired", "months", "paid"),
    [
        pytest.param(date(2025, 1, 1), 6, "217.82", id="six"),
        pytest.param(date(2025, 1, 1), 0, "0", id="none"),
        pytest.param(date(2026, 7, 1), 3, "108.91", id="three-of-the-six-matured"),
        pytest.param(date(2026, 7, 1), 9, "217.83", id="not-above-the-matured"),
    ],
)
def test_the_months_on_shifts_of_the_tredicesima(
    hired: date, months: int, paid: str
) -> None:
    """A twelfth of 435.6468, 36.3039, for each month on shifts."""
    facts = {"thirteenth_shift_months": months}
    more = _more(12, _CYCLE, kind="thirteenth", hired=hired, facts=facts)

    assert more == Decimal(paid)


@pytest.mark.parametrize("months", [-1, 13])
def test_the_months_on_shifts_are_at_most_twelve(months: int) -> None:
    """The tredicesima has twelve."""
    with pytest.raises(InvalidInputError, match="thirteenth_shift_months"):
        month(12, kind="thirteenth", facts={"thirteenth_shift_months": months})


@pytest.mark.parametrize(
    ("sector", "role", "days", "paid"),
    [
        pytest.param(None, _CYCLE, 5, "99.58", id="3x7"),
        pytest.param(None, _CYCLE, 20, "398.31", id="3x7-twenty"),
        pytest.param("abrasivi", _TWO, 5, "7.51", id="abrasivi-2x5"),
    ],
)
def test_the_ferie_taken_hold_the_average(
    sector: str | None, role: str, days: int, paid: str
) -> None:
    """September: the days of ferie at 8 hours of the monthly divisor."""
    assert _more(9, role, "D1", sector, events=(_ferie(days),)) == Decimal(paid)


def test_a_part_timer_has_the_average_of_the_own_pay() -> None:
    """Twenty hours of forty: half of the 99.58 of five days.

    The day worker beside it has 39.19 of reduction hours paid by the month
    (art. 3 D 17), which the 3x7 cycle does not have.
    """
    half = {
        "weekly_hours": WeeklyHours(Decimal(20)),
        "full_time_weekly_hours": WeeklyHours(Decimal(40)),
    }
    more = _more(9, _CYCLE, events=(_ferie(5),), employment=half)

    assert more == Decimal("49.79") - Decimal("39.19")


def test_the_permits_do_not_hold_the_average() -> None:
    """Art. 10 names the ferie, not the hours of art. 12."""
    permit = LeaveTakenEvent(date(2026, 9, 7), LeaveBucket.ROL, Decimal(8))

    assert _more(9, _TWO, events=(permit,)) == 0


@pytest.mark.parametrize(
    ("number", "events", "employer", "paid"),
    [
        pytest.param(9, (), {}, "0", id="no-holiday"),
        pytest.param(9, (), {"patron_saint_day": "09-14"}, "19.92", id="patron"),
        pytest.param(12, (), {}, "39.83", id="two-holidays"),
        pytest.param(
            12,
            (
                HolidayWorkEvent(
                    date(2026, 12, 25),
                    None,
                    Decimal(8),
                    HolidayWorkKind.HOLIDAY_COMPENSATORY_REST,
                ),
            ),
            {},
            "19.92",
            id="one-worked",
        ),
    ],
)
def test_a_holiday_not_worked_holds_the_average(
    number: int, events: tuple[WorkEvent, ...], employer: dict[str, Any], paid: str
) -> None:
    """8 and 25 December 2026, Tuesday and Friday; the 26th is a Saturday."""
    assert _more(number, _CYCLE, events=events, employer=employer) == Decimal(paid)


def test_a_holiday_before_the_hire_is_not_paid() -> None:
    """Hired on 9 December 2026: the 25th alone."""
    assert _more(12, _CYCLE, hired=date(2026, 12, 9)) == Decimal("19.92")


def test_a_holiday_on_a_sunday_holds_the_average() -> None:
    """1 November 2026 on the 2x5: a 25th of the pay with the 4%."""
    result = month(11, employment={"roles": frozenset({_TWO})})

    assert amount(result, "sunday_holiday_2026-11-regular") == Decimal("100.68")


@pytest.mark.parametrize(
    ("event", "paid", "tfr"),
    [
        pytest.param(_SICK, "199.16", "13.75", id="sickness"),
        pytest.param(
            WorkInjuryEvent(date(2026, 9, 7), date(2026, 9, 20)),
            "179.24",
            "12.38",
            id="injury",
        ),
        pytest.param(
            MaternityLeaveEvent(date(2026, 9, 1), date(2026, 9, 30)),
            "435.65",
            "30.10",
            id="maternity",
        ),
    ],
)
def test_the_absences_and_their_tfr(event: WorkEvent, paid: str, tfr: str) -> None:
    """The average is in the pay of the three and in their TFR."""
    shifts, day = _pair(9, _CYCLE, events=(event,))

    assert shifts.period_gross - day.period_gross == Decimal(paid)
    assert _tfr(shifts) - _tfr(day) == Decimal(tfr)


@pytest.mark.parametrize(
    "leave",
    [
        PaternityLeaveEvent(
            _WEEK, paternity_base_pay=InpsSicknessBase(Decimal(2400), Decimal(0))
        ),
        GenderViolenceLeaveEvent(_WEEK),
    ],
    ids=["paternity", "violence"],
)
def test_the_leaves_of_the_law_hold_it_in_the_tfr_alone(leave: WorkEvent) -> None:
    """Five days: 99.58 more in the TFR base, the same pay."""
    shifts, day = _pair(9, _CYCLE, events=(leave,))

    assert shifts.period_gross == day.period_gross
    assert _base(shifts) - _base(day) == Decimal("99.58")


def test_a_holiday_of_a_sickness_is_paid_once() -> None:
    """Ill from 7 to 20 December: 199.16 with the 8th, and the 25th 19.92."""
    ill = SicknessEpisode(
        "s", date(2026, 12, 7), date(2026, 12, 20), has_dependants=True
    )

    assert _more(12, _CYCLE, events=(ill,)) == Decimal("219.08")


def test_the_end_pays_the_twelfths_of_the_tredicesima() -> None:
    """Nine twelfths of 96.81, or the three on shifts."""
    shifts, day = _pair(9, _TWO, ended=date(2026, 9, 30))
    three = {"thirteenth_shift_months": 3}
    part, _ = _pair(9, _TWO, ended=date(2026, 9, 30), facts=three)

    thirteenth = "extra_month_thirteenth_2026-09-regular"
    assert amount(shifts, thirteenth) - amount(day, thirteenth) == Decimal("72.61")
    assert amount(part, thirteenth) - amount(day, thirteenth) == Decimal("24.20")
