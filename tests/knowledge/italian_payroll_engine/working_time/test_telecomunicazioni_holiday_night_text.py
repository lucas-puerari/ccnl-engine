"""Telecomunicazioni art. 30 c. 12 and art. 28 c. 3: night and holiday work.

Coordinated text of the CCNL of 11 November 2025, PDF pp. 78 and 83.  The
premiums are on "minimo contrattuale di categoria, sovraminimi ad personam,
aumenti periodici di anzianità, ex indennità di contingenza": at level C1 in
2026 1,948.73 over 173, 11.2644 an hour, the sector element left out.  The
hours worked on a holiday are paid "in aggiunta alla normale retribuzione, con
la retribuzione oraria aumentata della maggiorazione": eight hours of 11.4956,
91.96, with the premium on top.  The premiums of eight hours are 13.52 (15%),
18.02 (20%), 28.84 (32%), 45.06 (50%), 49.56 (55%) and 54.07 (60%).

The weekly rest day is a "giorno festivo" too (art. 28 c. 1).  DECLARED
READING: with no rest after, the hours are beyond those of the month and are
paid with the premium.

A superminimo of 100.00 is in the hour, 2,088.73 over 173, and in the base of
the premium, 2,048.73 over 173: two overtime hours are 30.07, not 28.62.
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
    ShiftKind,
    ShiftWorkEvent,
)
from italian_payroll_engine.inputs import IndividualElement, Weekday
from tests.knowledge.italian_payroll_engine.telecomunicazioni_cases import (
    events_pay,
    run_tlc,
)

pytestmark = pytest.mark.census("telecomunicazioni-asstel")

_K = HolidayWorkKind
_EASTER_MONDAY = date(2026, 4, 6)
_SUNDAY = date(2026, 4, 12)


@pytest.mark.parametrize(
    ("kind", "day", "paid"),
    [
        (_K.HOLIDAY, _EASTER_MONDAY, ["45.06", "91.96"]),
        (_K.NIGHT_HOLIDAY, _EASTER_MONDAY, ["54.07", "91.96"]),
        (_K.NIGHT_HOLIDAY_SHIFT, _EASTER_MONDAY, ["49.56", "91.96"]),
        (_K.REST_DAY, _SUNDAY, ["45.06", "91.96"]),
        (_K.HOLIDAY_COMPENSATORY_REST, _EASTER_MONDAY, ["13.52"]),
        (_K.NIGHT_HOLIDAY_COMPENSATORY_REST, _EASTER_MONDAY, ["49.56"]),
        (_K.SUNDAY, _SUNDAY, ["0.00"]),
    ],
    ids=[
        "holiday",
        "night-holiday",
        "night-holiday-shifts",
        "rest-day-without-rest",
        "holiday-with-rest",
        "night-holiday-with-rest",
        "sunday-with-rest",
    ],
)
def test_eight_holiday_hours(kind: HolidayWorkKind, day: date, paid: list[str]) -> None:
    """The premium, and the hours themselves when no rest follows."""
    event = HolidayWorkEvent(day, hours=Decimal(8), kind=kind)

    assert sorted(events_pay(run_tlc(4, events=(event,)))) == paid


@pytest.mark.parametrize(
    ("level", "subsector", "night", "festive_night"),
    [("C1", None, "13.52", "45.06"), ("CRM-C1", "crm_bpo", "13.17", "43.90")],
)
def test_rotating_sundays_and_named_holidays(
    level: str, subsector: str | None, night: str, festive_night: str
) -> None:
    """Art. 29 c. 2 p. 80: 'questa ultima è considerata giorno lavorativo'.

    Art. 30 c. 12 p. 83: eight hours at 0% on an ordinary Sunday by day,
    15% for ordinary night on shifts, 50% for a festive night with rest.
    January general TEM 1948.73 and April CRM TEM 1898.73, each / 173.
    Art. 28 cc. 3-5 p. 78 preserves the named holiday rules on 1 November.
    """
    employer = {} if subsector is None else {"subsector": subsector}
    for month, day, kind, expected in (
        (4, _SUNDAY, _K.SUNDAY, "0.00"),
        (4, _SUNDAY, _K.NIGHT_SUNDAY, night),
        (4, _SUNDAY, _K.NIGHT_HOLIDAY_SHIFT_COMPENSATORY_REST, night),
        (
            11,
            date(2026, 11, 1),
            _K.NIGHT_HOLIDAY_SHIFT_COMPENSATORY_REST,
            festive_night,
        ),
    ):
        event = HolidayWorkEvent(day, hours=Decimal(8), kind=kind)
        result = run_tlc(
            month,
            level=level,
            employer=employer,
            employment={"weekly_rest_day": Weekday.MONDAY},
            events=(event,),
        )
        assert events_pay(result) == [expected]


def test_eight_night_hours() -> None:
    """32% of eight hours of 11.2644 for who does not work on shifts."""
    event = NightShiftEvent(date(2026, 3, 12), hours=Decimal(8))

    assert events_pay(run_tlc(events=(event,))) == ["28.84"]


def test_eight_night_hours_on_shifts() -> None:
    """15% for the "turni avvicendati"."""
    event = ShiftWorkEvent(date(2026, 3, 12), hours=Decimal(8), kind=ShiftKind.NIGHT)

    assert events_pay(run_tlc(events=(event,))) == ["13.52"]


@pytest.mark.parametrize(
    "event",
    [
        NightShiftEvent(
            date(2026, 3, 12), hours=Decimal(8), service="compensatory_rest"
        ),
        ShiftWorkEvent(
            date(2026, 3, 12),
            hours=Decimal(8),
            kind=ShiftKind.NIGHT,
            service="compensatory_rest",
        ),
    ],
    ids=["others", "shifts"],
)
def test_eight_night_hours_with_a_rest(event: NightShiftEvent | ShiftWorkEvent) -> None:
    """The two columns of "Lavoro notturno con riposo compensativo", 20%."""
    assert events_pay(run_tlc(events=(event,))) == ["18.02"]


@pytest.mark.parametrize(
    ("elements", "paid"),
    [((), "28.62"), ((IndividualElement("superminimo", Decimal(100)),), "30.07")],
    ids=["minimum", "superminimo"],
)
def test_the_superminimo_is_in_the_premium(
    elements: tuple[IndividualElement, ...], paid: str
) -> None:
    """Art. 30 c. 11: "sovraminimi ad personam"; two hours with the 25%."""
    event = OvertimeEvent(date(2026, 3, 12), Decimal(2))
    result = run_tlc(employment={"individual_elements": elements}, events=(event,))

    assert events_pay(result) == [paid]
