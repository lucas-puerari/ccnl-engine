"""Area Meccanica artigianato, art. 22: the hours of each sector.

EBNA print of 2026, pp. 118-120.  Metalmeccanica: overtime 25%, night 15%,
holiday 45%, overtime at night 55%.  Orafi: the same, night 25% and 15% in
shifts, "lavoro festivo con riposo compensativo: 8%".  Odontotecnico: night 25%.
Restauro has no table: that of the Orafi, a declared reading.

"Non si considera lavoro festivo il lavoro prestato nei giorni di domenica dagli
operai che godono del riposo compensativo in altro giorno della settimana; per il
Settore Odontotecnico tale disposizione è riferita a tutti i lavoratori."

The hour of level 4 in March 2026, minimum and three increments over 173:
1722.14 / 173 = 9.95457, 1727.57 / 173 = 9.98595 (Orafi), 1643.52 / 173 = 9.50012
(Odontotecnica), 1888.71 / 173 = 10.91740 (Restauro).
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
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.metal_builders import (
    crafts_run,
    posted,
)

pytestmark = pytest.mark.census("metalmeccanico-artigianato")

_DAY = date(2026, 3, 12)
_K = OvertimeKind
_H = HolidayWorkKind
_IMPIEGATO = WorkerCategory.IMPIEGATO


@pytest.mark.parametrize(
    ("sector", "kind", "pay"),
    [
        ("metalmeccanica", _K.WEEKDAY, "49.77"),
        ("metalmeccanica", _K.NIGHT, "61.72"),
        ("metalmeccanica", _K.HOLIDAY, "57.74"),
        ("metalmeccanica", _K.SATURDAY, "52.26"),
        ("orafi", _K.WEEKDAY, "49.93"),
        ("orafi", _K.NIGHT, "61.91"),
        ("orafi", _K.HOLIDAY, "57.92"),
        ("orafi", _K.SATURDAY, "52.43"),
        ("odontotecnica", _K.WEEKDAY, "47.50"),
        ("odontotecnica", _K.NIGHT, "58.90"),
        ("odontotecnica", _K.HOLIDAY, "55.10"),
        ("odontotecnica", _K.SATURDAY, "49.88"),
        ("restauro", _K.WEEKDAY, "54.59"),
        ("restauro", _K.NIGHT, "67.69"),
        ("restauro", _K.HOLIDAY, "63.32"),
        ("restauro", _K.SATURDAY, "57.32"),
    ],
)
def test_four_hours_of_overtime(sector: str, kind: OvertimeKind, pay: str) -> None:
    """25%, 55% at night, 45% on a holiday; Saturday 25% and 50% past 3 hours."""
    event = OvertimeEvent(_DAY, Decimal(4), kind=kind)
    assert posted(crafts_run(event, sector=sector))["evt0"] == Decimal(pay)


@pytest.mark.parametrize(
    ("sector", "category", "pay"),
    [
        ("metalmeccanica", _IMPIEGATO, "57.74"),
        ("metalmeccanica", WorkerCategory.OPERAIO, "49.77"),
        ("odontotecnica", _IMPIEGATO, "47.50"),
    ],
)
def test_overtime_on_a_sunday_with_the_rest_elsewhere(
    sector: str, category: WorkerCategory, pay: str
) -> None:
    """45% to an impiegato, 25% to an operaio and to all in Odontotecnica."""
    event = OvertimeEvent(_DAY, Decimal(4), kind=_K.SUNDAY)
    paid = posted(crafts_run(event, sector=sector, category=category))
    assert paid["evt0"] == Decimal(pay)


@pytest.mark.parametrize(
    ("sector", "night", "shift"),
    [
        ("metalmeccanica", "11.95", "11.95"),
        ("orafi", "19.97", "11.98"),
        ("odontotecnica", "19.00", "19.00"),
        ("restauro", "21.83", "13.10"),
    ],
)
def test_eight_ordinary_hours_at_night(sector: str, night: str, shift: str) -> None:
    """The premium alone, the hours being in the monthly pay."""
    alone = crafts_run(NightShiftEvent(_DAY, hours=Decimal(8)), sector=sector)
    turned = crafts_run(
        ShiftWorkEvent(_DAY, hours=Decimal(8), kind=ShiftKind.NIGHT), sector=sector
    )
    assert posted(alone)["evt0"] == Decimal(night)
    assert posted(turned)["evt0"] == Decimal(shift)


@pytest.mark.parametrize(
    ("sector", "kind", "category", "premium", "hours"),
    [
        ("metalmeccanica", _H.HOLIDAY, None, "35.84", "79.64"),
        ("metalmeccanica", _H.REST_DAY, None, "35.84", "79.64"),
        ("metalmeccanica", _H.NIGHT_HOLIDAY, None, "35.84", "79.64"),
        ("metalmeccanica", _H.SUNDAY, None, "0.00", None),
        ("metalmeccanica", _H.SUNDAY, _IMPIEGATO, "35.84", None),
        ("metalmeccanica", _H.NIGHT_SUNDAY, None, "11.95", None),
        ("metalmeccanica", _H.NIGHT_SUNDAY, _IMPIEGATO, "35.84", None),
        ("orafi", _H.HOLIDAY, None, "35.95", "79.89"),
        ("orafi", _H.HOLIDAY_COMPENSATORY_REST, None, "6.39", None),
        ("orafi", _H.SUNDAY, None, "6.39", None),
        ("orafi", _H.SUNDAY, _IMPIEGATO, "6.39", None),
        ("orafi", _H.NIGHT_SUNDAY, None, "19.97", None),
        ("odontotecnica", _H.HOLIDAY, None, "34.20", "76.00"),
        ("odontotecnica", _H.REST_DAY, None, "34.20", "76.00"),
        ("odontotecnica", _H.SUNDAY, _IMPIEGATO, "0.00", None),
        ("odontotecnica", _H.NIGHT_SUNDAY, None, "19.00", None),
        ("restauro", _H.HOLIDAY, None, "39.30", "87.34"),
        ("restauro", _H.NIGHT_HOLIDAY, None, "39.30", "87.34"),
        ("restauro", _H.SUNDAY, None, "6.99", None),
    ],
)
def test_eight_ordinary_hours_on_a_holiday(
    sector: str,
    kind: HolidayWorkKind,
    category: WorkerCategory | None,
    premium: str,
    hours: str | None,
) -> None:
    """45% beside the hours; the Sunday with the rest elsewhere by sector."""
    event = HolidayWorkEvent(_DAY, hours=Decimal(8), kind=kind)
    worker = category or WorkerCategory.OPERAIO
    paid = posted(crafts_run(event, sector=sector, category=worker))
    assert paid["evt0"] == Decimal(premium)
    assert paid.get("evt0_hours") == (None if hours is None else Decimal(hours))


@pytest.mark.parametrize(
    ("sector", "pay"),
    [
        ("metalmeccanica", "36.75"),
        ("odontotecnica", "36.75"),
        ("orafi", "0.00"),
        ("restauro", "0.00"),
    ],
)
def test_a_day_of_trasferta(sector: str, pay: str) -> None:
    """Arts. 30 and 30 bis (pp. 155-165): the other two sectors have no clause."""
    event = TravelAllowanceEvent(
        _DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        meals=2,
        overnight=True,
        travel_hours=Decimal(0),
    )
    assert posted(crafts_run(event, sector=sector))["evt0"] == Decimal(pay)
