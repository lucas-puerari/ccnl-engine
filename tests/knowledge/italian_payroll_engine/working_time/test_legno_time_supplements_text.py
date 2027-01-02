"""Legno arredamento industria: overtime, night, holiday and shift work.

Art. 27 of the renewal of 3 September 2026 (PDF pp. 19-20), percentages "da
calcolarsi sulla retribuzione base (minimo tabellare, più l'indennità di
contingenza)".  Art. 63 (p. 40): the changes start "dalla data di
sottoscrizione".  Before, art. 27 of 2020 (PDF pp. 29-30).  Operai and
impiegati, until 2 September 2026 and after:

- weekday overtime 28%, then 30%; night overtime 50%; holiday overtime 50%
  and 60%; night holiday overtime 60% and 70%, then 70%;
- holiday and rest day 40% and 50%, then 50%; night outside shifts 35% and
  30%, then 35%; night in shifts 30%.

The hour: "si divide lo stipendio stesso per 174" (2010, art. 112, p. 137;
arts. 65 and 96 alike), the whole monthly pay.  Art. 23 (2010, p. 68): hours
on a holiday "saranno compensate in aggiunta alla normale retribuzione mensile
con la retribuzione oraria, aumentata della maggiorazione"; the engine takes
that hour on minimum and contingenza.  Art. 24 (p. 69): a rest day moved
without notice pays the percentage alone.

Minimum and contingenza, and whole pay with the EDR of 10.33: AS1 2,246.71
and 2,257.04 from September 2026, 2,151.71 and 2,162.04 before; AS2 2,323.06
and 2,333.39, before 2,223.81 and 2,234.14.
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
)
from italian_payroll_engine.inputs import IndividualElement, WorkerCategory
from tests.knowledge.italian_payroll_engine.legno_cases import events_paid, month

pytestmark = pytest.mark.census("legno-arredamento-federlegno")

_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_HOUR, _SHIFT = Decimal(1), Decimal(8)
_JUNE, _SEPTEMBER = (2026, 6), (2026, 9)


@pytest.mark.parametrize("kind", [HolidayWorkKind.HOLIDAY, HolidayWorkKind.REST_DAY])
@pytest.mark.parametrize(
    ("category", "day", "amounts"),
    [
        pytest.param(
            _OPERAIO, date(2026, 6, 2), ("40.90", "102.24"), id="operaio-2020"
        ),
        pytest.param(
            _IMPIEGATO, date(2026, 6, 2), ("51.12", "102.24"), id="clerk-2020"
        ),
        pytest.param(_OPERAIO, date(2026, 9, 2), ("42.72", "106.81"), id="day-before"),
        pytest.param(_OPERAIO, date(2026, 9, 3), ("53.40", "106.81"), id="signing-day"),
        pytest.param(
            _IMPIEGATO, date(2026, 9, 6), ("53.40", "106.81"), id="clerk-2026"
        ),
    ],
)
def test_eight_hours_on_a_holiday_or_rest_day(
    category: WorkerCategory,
    day: date,
    amounts: tuple[str, str],
    kind: HolidayWorkKind,
) -> None:
    """Art. 23 p. 68: the premium, and the hours on top of the monthly pay.

    AS2, June: 8 x 2,223.81 / 174 = 102.24, x 40% = 40.90, x 50% = 51.12.
    September: 8 x 2,323.06 / 174 = 106.81, x 40% = 42.72, x 50% = 53.40.
    """
    event = HolidayWorkEvent(day, hours=_SHIFT, kind=kind)

    result = month("AS2", (day.year, day.month), event, category=category)

    assert events_paid(result) == [Decimal(a) for a in amounts]


@pytest.mark.parametrize(
    ("when", "category", "premium"),
    [
        pytest.param(_JUNE, _OPERAIO, "40.90", id="operaio-2020"),
        pytest.param(_JUNE, _IMPIEGATO, "51.12", id="clerk-2020"),
        pytest.param(_SEPTEMBER, _OPERAIO, "53.40", id="operaio-2026"),
        pytest.param(_SEPTEMBER, _IMPIEGATO, "53.40", id="clerk-2026"),
    ],
)
def test_a_rest_day_moved_without_notice(
    when: tuple[int, int], category: WorkerCategory, premium: str
) -> None:
    """2010 art. 24 p. 69: eight hours, "maggiorazione [...] fermo il riposo"."""
    kind = HolidayWorkKind.HOLIDAY_COMPENSATORY_REST
    event = HolidayWorkEvent(date(*when, 7), hours=_SHIFT, kind=kind)

    assert events_paid(month("AS2", when, event, category=category)) == [
        Decimal(premium)
    ]


@pytest.mark.parametrize(
    ("kind", "category", "june", "september"),
    [
        pytest.param(OvertimeKind.WEEKDAY, _OPERAIO, "16.42", "17.42", id="weekday"),
        pytest.param(OvertimeKind.NIGHT, _OPERAIO, "19.23", "20.09", id="night"),
        pytest.param(OvertimeKind.HOLIDAY, _OPERAIO, "19.23", "20.09", id="holiday"),
        pytest.param(
            OvertimeKind.HOLIDAY, _IMPIEGATO, "20.51", "21.42", id="holiday-clerk"
        ),
        pytest.param(
            OvertimeKind.NIGHT_HOLIDAY, _OPERAIO, "20.51", "22.76", id="night-holiday"
        ),
        pytest.param(
            OvertimeKind.NIGHT_HOLIDAY,
            _IMPIEGATO,
            "21.79",
            "22.76",
            id="night-holiday-clerk",
        ),
    ],
)
def test_one_overtime_hour(
    kind: OvertimeKind, category: WorkerCategory, june: str, september: str
) -> None:
    """Art. 27, 2020 pp. 29-30 and 2026 p. 20, one hour at AS2.

    June: 2,234.14 / 174 = 12.83989, the percentage on 2,223.81 / 174 =
    12.78052.  September: 13.41029 and 13.35092.  Weekday 12.83989 +
    3.57854 = 16.42 and 13.41029 + 4.00528 = 17.42.
    """
    paid = [
        events_paid(
            month(
                "AS2",
                when,
                OvertimeEvent(date(*when, 9), _HOUR, kind=kind),
                category=category,
            )
        )
        for when in (_JUNE, _SEPTEMBER)
    ]

    assert paid == [[Decimal(june)], [Decimal(september)]]


@pytest.mark.parametrize(
    ("merit", "amount"),
    [("0.00", "17.11"), ("100.00", "17.68")],
    ids=["steps", "merit"],
)
def test_the_hour_holds_steps_and_merit_the_premium_does_not(
    merit: str, amount: str
) -> None:
    """2010 art. 112 p. 137: steps and "aumenti di merito" are in the hour.

    AS1, five steps of 9.09: 2,302.49 / 174 = 13.23270, and 30% of 2,246.71 /
    174 = 3.87364: 17.11.  With 100.00 of merit 13.80741 + 3.87364 = 17.68.
    """
    elements = (IndividualElement("merito", Decimal(merit)),) if merit != "0.00" else ()
    event = OvertimeEvent(date(2026, 9, 9), _HOUR)
    result = month(
        "AS1",
        _SEPTEMBER,
        event,
        hired=date(2014, 1, 1),
        employment={"individual_elements": elements},
    )

    assert events_paid(result) == [Decimal(amount)]


@pytest.mark.parametrize(
    ("when", "category", "premium"),
    [
        pytest.param(_JUNE, _OPERAIO, "35.79", id="operaio-2020"),
        pytest.param(_JUNE, _IMPIEGATO, "30.67", id="clerk-2020"),
        pytest.param(_SEPTEMBER, _OPERAIO, "37.38", id="operaio-2026"),
        pytest.param(_SEPTEMBER, _IMPIEGATO, "37.38", id="clerk-2026"),
    ],
)
def test_eight_night_hours_outside_shifts(
    when: tuple[int, int], category: WorkerCategory, premium: str
) -> None:
    """Art. 27 row 3: 8 x 12.78052 x 35% or 30%; 8 x 13.35092 x 35%."""
    event = NightShiftEvent(date(*when, 9), hours=_SHIFT)

    assert events_paid(month("AS2", when, event, category=category)) == [
        Decimal(premium)
    ]


@pytest.mark.parametrize(
    ("event", "premium", "tfr"),
    [
        pytest.param(
            ShiftWorkEvent(date(2026, 9, 7), hours=Decimal(40), kind=ShiftKind.NIGHT),
            "160.21",
            "172.24",
            id="in-shifts",
        ),
        pytest.param(
            NightShiftEvent(date(2026, 9, 7), hours=Decimal(40)),
            "186.91",
            "160.24",
            id="outside-shifts",
        ),
        pytest.param(
            OvertimeEvent(date(2026, 9, 9), Decimal(10), non_occasional=True),
            "174.16",
            "160.30",
            id="overtime",
        ),
    ],
)
def test_only_the_shift_premiums_enter_the_tfr(
    event: ShiftWorkEvent | NightShiftEvent | OvertimeEvent, premium: str, tfr: str
) -> None:
    """2010 art. 54 pp. 97-98: "tassativamente [...] maggiorazioni per turni".

    Declared reading: art. 26 of 2020 (p. 28) calls the shift premium
    "comprensiva della incidenza sugli istituti indiretti, differiti".
    AS2: 40 x 13.35092 x 30% = 160.21; (2,333.39 + 160.21) / 13.5 = 184.71,
    less 0.5% of 2,494 = 12.47: 172.24.  Night outside shifts 186.91:
    172.84 - 0.5% of 2,520 = 160.24.  Ten overtime hours 174.16: 160.30.
    """
    result = month("AS2", _SEPTEMBER, event)
    quota = [i.amount for i in result.pay_items if i.item_id.startswith("tfr_")]

    assert events_paid(result) == [Decimal(premium)]
    assert quota == [Decimal(tfr)]
