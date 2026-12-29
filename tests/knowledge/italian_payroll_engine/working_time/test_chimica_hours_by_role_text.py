"""Chimica: the hours of the continuous cycle, the discontinui and the quadri.

Text of 19 July 2018; TEM of July 2026.  The hour of a D1 is 2,420.26 / 175 =
13.8301, of the Fibre 2,356.26 / 175 = 13.4643, of the Abrasivi 2,166.50 / 173 =
12.5231, of a level D of the Lubrificanti e GPL 2,485 / 175 = 14.20.

- Art. 9 F (p. 50) and the scheme of p. 53, 3x7 and 2x7: the hours added to the
  week take 10% for four, 25% for four, 35% past eight; at night 50, 60, 75%; on a
  holiday 54% ("4+50") and, past four, 70%, at night 96% ("46+50").  An added day
  of eight hours, 4 x 1.10 + 4 x 1.25 = 9.40 hours, 130.00; four more in the week
  5.40, 74.68; at night 12.40, 171.49; on a holiday 4 x 1.54 + 4 x 1.70 = 12.96,
  179.24, at night 8 x 1.96 = 15.68, 216.86.  DECLARED READING: the hours of
  the week are of every kind together: four of the day and four of the night are
  60.85 + 88.51.  The night hours have the 13.50 EUR every eight of art. 9 H
  besides (declared reading): 13.50 for eight, 6.75 for four, 3.38 for two.
- Art. 22 B (p. 78), the discontinui: plain hours to the 48th, 10% to the 60th, 35%
  past it or past ten a day: two hours 27.66, 30.43, 37.34.  The month of a longer
  week is the hours over those of the others, 37h45: 48 hours, 2,420.26 x 48 / 37.75
  = 3,077.42; 38 in the Abrasivi: 2,166.50 x 48 / 38 = 2,736.63.  Lubrificanti e GPL
  (p. 79): 30% past the 45th hour, 44 for the drivers of the tankers: 36.92, and
  28.40 before; 45 hours a week, 2,485 x 45 / 37.75 = 2,962.25.
- Art. 22 B (pp. 78-79), the night watchman: 10% in place of 50%: eight hours 11.06.
- Art. 21 point 9 (pp. 77-78), categories A and B: 1/25 of the TEM for a service at
  night or on a rest day, 1/50 under half a day: A1 3,338.48, 133.54 and 66.77; the
  Abrasivi have it for the A1 alone, 3,046.98: 121.88.
- Art. 9 E (p. 50), p. 213 and p. 261: 10%, not 5%, for the hours added to a
  multi-period programme from 37h45 (38) to 40: 30.43, 27.55 and 31.24.
- Art. 8 B 3 (p. 43), the continuous cycle of the Abrasivi and the Lubrificanti e
  GPL: "si considera prestazione straordinaria quella aggiuntiva" to the programme,
  so 26 and 30% before the 40th hour too: two hours 31.56 and 36.92.
- Chapter XVII, art. 11 (p. 263): the hours of 24 and 31 December past the first
  four are paid once more, with no premium: four hours of a D 56.80, nothing to the
  workers of the continuous cycle.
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
)
from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.chimica_cases import month

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_O = OvertimeKind
_THURSDAY, _FRIDAY = date(2026, 9, 10), date(2026, 9, 11)


def _run(
    *events: WorkEvent,
    role: str | None = None,
    level: str = "D1",
    sector: str | None = None,
    number: int = 9,
    week: str | None = None,
) -> PeriodResult:
    facts = (
        {} if week is None else {"full_time_weekly_hours": WeeklyHours(Decimal(week))}
    )
    if week is not None:
        facts["weekly_hours"] = WeeklyHours(Decimal(week))
    return month(
        number,
        level,
        sector,
        events=events,
        employment={
            "category": "quadro" if level == "A1" else "impiegato",
            "roles": frozenset() if role is None else frozenset({role}),
            **facts,
        },
    )


def _paid(
    *events: WorkEvent,
    role: str | None = None,
    level: str = "D1",
    sector: str | None = None,
    number: int = 9,
) -> Decimal:
    """Return what the events add to the gross of the month.

    Returns:
        The gross with them less the gross without.
    """
    worked = _run(*events, role=role, level=level, sector=sector, number=number)
    plain = _run(role=role, level=level, sector=sector, number=number)
    return worked.period_gross - plain.period_gross


def _extra(
    hours: int,
    kind: OvertimeKind = _O.WEEKDAY,
    day: date = _THURSDAY,
    before: str | None = None,
) -> OvertimeEvent:
    return OvertimeEvent(
        event_date=day,
        hours=Decimal(hours),
        kind=kind,
        weekly_hours_before=None if before is None else Decimal(before),
    )


@pytest.mark.parametrize("role", ["turno_3x7", "turno_2x7"])
@pytest.mark.parametrize(
    ("events", "paid"),
    [
        pytest.param((_extra(8),), "130.00", id="a-day-10-25"),
        pytest.param((_extra(8, before="32"),), "130.00", id="whatever-the-week"),
        pytest.param((_extra(8), _extra(4, day=_FRIDAY)), "204.68", id="past-8-35"),
        pytest.param((_extra(8, _O.NIGHT),), "184.99", id="night-50-60"),
        pytest.param(
            (_extra(8), _extra(2, _O.NIGHT, _FRIDAY)), "181.79", id="night-75"
        ),
        pytest.param((_extra(8, _O.HOLIDAY),), "179.24", id="festive-54-70"),
        pytest.param((_extra(8, _O.NIGHT_HOLIDAY),), "230.36", id="festive-night"),
        pytest.param(
            (_extra(4), _extra(4, _O.NIGHT, _FRIDAY)), "156.11", id="day-and-night"
        ),
        pytest.param(
            (_extra(8), _extra(4, day=date(2026, 9, 14))), "190.85", id="another-week"
        ),
    ],
)
def test_the_hours_added_to_the_continuous_cycle(
    role: str, events: tuple[WorkEvent, ...], paid: str
) -> None:
    """Art. 9 F: the first four, the next four and the others of the week."""
    assert _paid(*events, role=role) == Decimal(paid)


def test_the_continuous_cycle_of_the_fibre() -> None:
    """4 x 1.10 + 4 x 1.25 = 9.40 hours of 13.4643."""
    assert _paid(_extra(8), role="turno_3x7", sector="fibre") == Decimal("126.56")


def test_a_week_begun_in_the_month_before_asks_for_its_hours() -> None:
    """Tuesday 1 September 2026: Monday was in August."""
    event = _extra(4, day=date(2026, 9, 1))
    issues = _run(event, role="turno_3x7").issues

    assert "overtime_supplementary_week_unknown" in {i.code for i in issues}


@pytest.mark.parametrize(
    ("week", "sector", "level", "gross"),
    [
        pytest.param("48", None, "D1", "3077.42", id="chimica-48"),
        pytest.param("40", None, "D1", "2564.51", id="chimica-40"),
        pytest.param("48", "abrasivi", "D1", "2736.63", id="abrasivi-48"),
        pytest.param("45", "lubrificanti", "D", "2962.25", id="lubrificanti-45"),
    ],
)
def test_the_month_of_a_discontinuo(
    week: str, sector: str | None, level: str, gross: str
) -> None:
    """The hours of the week over those of the others."""
    worked = _run(role="discontinuo", week=week, sector=sector, level=level)

    assert worked.period_gross == Decimal(gross)


def test_the_thirteenth_of_a_discontinuo_follows_the_week() -> None:
    """Twelve months at 48 hours: a month of 3,077.42."""
    paid = month(
        12,
        kind="thirteenth",
        employment={
            "roles": frozenset({"discontinuo"}),
            "weekly_hours": WeeklyHours(Decimal(48)),
            "full_time_weekly_hours": WeeklyHours(Decimal(48)),
        },
    )

    assert paid.period_gross == Decimal("3077.42")


@pytest.mark.parametrize(
    ("before", "in_day", "paid"),
    [
        pytest.param("40", None, "27.66", id="to-48-plain"),
        pytest.param("48", None, "30.43", id="past-48-10"),
        pytest.param("60", None, "37.34", id="past-60-35"),
        pytest.param("40", "10", "37.34", id="past-10-a-day-35"),
    ],
)
def test_the_overtime_of_a_discontinuo(
    before: str, in_day: str | None, paid: str
) -> None:
    """Two hours after those of the week and of the day."""
    event = OvertimeEvent(
        event_date=_THURSDAY,
        hours=Decimal(2),
        weekly_hours_before=Decimal(before),
        daily_hours_before=None if in_day is None else Decimal(in_day),
    )

    assert _paid(event, role="discontinuo") == Decimal(paid)


@pytest.mark.parametrize(
    ("role", "before", "paid"),
    [
        pytest.param("discontinuo", "43", "28.40", id="to-45-plain"),
        pytest.param("discontinuo", "45", "36.92", id="past-45-30"),
        pytest.param("autista_autobotte", "42", "28.40", id="driver-to-44"),
        pytest.param("autista_autobotte", "44", "36.92", id="driver-past-44"),
    ],
)
def test_the_overtime_of_a_discontinuo_of_the_lubrificanti(
    role: str, before: str, paid: str
) -> None:
    """Two hours of a level D: 30% past 45, or 44 for the drivers."""
    event = _extra(2, before=before)

    assert _paid(event, role=role, level="D", sector="lubrificanti") == Decimal(paid)


@pytest.mark.parametrize(
    ("sector", "level", "role", "paid"),
    [
        pytest.param(None, "D1", "guardiano", "11.06", id="watchman"),
        pytest.param(None, "D1", None, "55.32", id="another-worker"),
        pytest.param("fibre", "D1", "guardiano", "10.77", id="fibre"),
        pytest.param("abrasivi", "D1", "guardiano", "10.02", id="abrasivi"),
        pytest.param("lubrificanti", "D", "guardiano", "11.36", id="lubrificanti"),
    ],
)
def test_the_night_of_the_watchman(
    sector: str | None, level: str, role: str | None, paid: str
) -> None:
    """Eight hours at 10% of the hour."""
    night = NightShiftEvent(event_date=_THURSDAY, hours=Decimal(8))

    assert _paid(night, role=role, level=level, sector=sector) == Decimal(paid)


@pytest.mark.parametrize(
    ("level", "sector", "hours", "paid"),
    [
        pytest.param("A1", None, "8", "133.54", id="a-day"),
        pytest.param("A1", None, "4", "133.54", id="half-a-day"),
        pytest.param("A1", None, "3.5", "66.77", id="less"),
        pytest.param("A1", "abrasivi", "8", "121.88", id="abrasivi"),
    ],
)
def test_the_extra_service_of_a_manager(
    level: str, sector: str | None, hours: str, paid: str
) -> None:
    """1/25 or 1/50 of the TEM, at night as on a rest day."""
    night = NightShiftEvent(event_date=_THURSDAY, hours=Decimal(hours))
    rest = HolidayWorkEvent(
        event_date=date(2026, 9, 12),
        hours=Decimal(hours),
        kind=HolidayWorkKind.REST_DAY,
    )

    assert _paid(night, level=level, sector=sector) == Decimal(paid)
    assert _paid(rest, level=level, sector=sector) == Decimal(paid)


@pytest.mark.parametrize(
    ("sector", "level", "before", "paid"),
    [
        pytest.param(None, "D1", "37.75", "30.43", id="chimica"),
        pytest.param(None, "D1", "44", "34.58", id="chimica-past-44"),
        pytest.param("abrasivi", "D1", "38", "27.55", id="abrasivi"),
        pytest.param("abrasivi", "D1", "44", "32.56", id="abrasivi-past-44"),
        pytest.param("lubrificanti", "D", "37.75", "31.24", id="lubrificanti"),
        pytest.param("lubrificanti", "D", "40", "36.92", id="lubrificanti-past-40"),
    ],
)
def test_the_hours_added_to_a_multi_period_programme(
    sector: str | None, level: str, before: str, paid: str
) -> None:
    """Two hours of a worker on a programme of several weeks."""
    event = _extra(2, before=before)

    assert _paid(
        event, role="orario_pluriperiodale", level=level, sector=sector
    ) == Decimal(paid)


@pytest.mark.parametrize(
    ("day", "role", "paid"),
    [
        pytest.param(24, None, "56.80", id="24-december"),
        pytest.param(31, None, "56.80", id="31-december"),
        pytest.param(24, "turno_3x7", "0", id="3x7"),
        pytest.param(31, "turno_2x7", "0", id="2x7"),
        pytest.param(8, None, "85.20", id="a-holiday"),
    ],
)
def test_the_afternoon_of_24_and_31_december(
    day: int, role: str | None, paid: str
) -> None:
    """Four hours past the first four of a level D."""
    work = HolidayWorkEvent(
        event_date=date(2026, 12, day),
        hours=Decimal(4),
        kind=HolidayWorkKind.HOLIDAY,
    )

    assert _paid(
        work, role=role, level="D", sector="lubrificanti", number=12
    ) == Decimal(paid)


@pytest.mark.parametrize(
    ("sector", "level", "role", "paid"),
    [
        pytest.param("abrasivi", "D1", "turno_3x7", "31.56", id="abrasivi"),
        pytest.param("abrasivi", "D1", "turno_semicontinuo", "26.30", id="abrasivi-5"),
        pytest.param("lubrificanti", "D", "turno_3x7", "36.92", id="lubrificanti"),
    ],
)
def test_the_hours_added_to_the_cycle_of_a_sector(
    sector: str, level: str, role: str, paid: str
) -> None:
    """Overtime from the first hour, whatever the week holds."""
    event = _extra(2, before="38")

    assert _paid(event, role=role, level=level, sector=sector) == Decimal(paid)
