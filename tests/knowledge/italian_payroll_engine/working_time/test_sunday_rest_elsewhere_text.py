"""The Sunday of a worker who rests on another day, in ten CCNLs of the industry.

Ten hours of overtime and eight ordinary hours on Sunday 8 November 2026, the
weekly rest on Tuesday.  The hour is the monthly pay over the divisor.

Overtime, the Sundays being festive days of the CCNL:
- metalmeccanico-confapi art. 29 f), m) (PDF p. 101): 35%, at night 55%, in
  shifts 50%. L5: 2,256.20 / 173 = 13.041618: 176.06, 202.15, 195.62;
- metalmeccanico-confimi-pmi art. 27 f), m) (PDF pp. 135-136), the same.
  L7: 2,591.17 / 173 = 14.977861: 202.20, 232.16, 224.67;
- metalmeccanica-cooperative art. 7 f), m) (PDF p. 100), the same.
  C3: 2,216.63 / 173 = 12.812890: 172.97, 198.60, 192.19;
- calzaturiero art. 34 (PDF p. 88): 50%, at night 60%.
  L3: 1,891.45 / 169 = 11.192012: 167.88, 179.07;
- pelli-cuoio art. 38 (PDF p. 71): 50%, at night 70%.
  L4: 2,000.26 / 173 = 11.562197: 173.43, 196.56;
- tessile art. 36 (PDF p. 56): 61%, at night 66%.
  L4: 1,938.95 / 173 = 11.207803: 180.45, 186.05;
- lapidei-industria art. 17 row 3 (PDF p. 26): 50%, by the general criterion
  (30% on the other reading).  CS: 2,290.89 / 174 = 13.166034: 197.49.

Overtime, that Sunday not being a festive day:
- materiali-costruzione-lapidei-confapi art. 21 (PDF p. 86): "la domenica
  viene considerata giorno lavorativo": 30%, at night 50%.
  L4: 2,225.07 / 174 = 12.787759: 166.24, 191.82;
- vetro art. 19 (PDF p. 86), festive is the Sunday "senza riposo
  compensativo": 18% of the first eight hours over 40, at night 50%; in shifts
  the 38% and 58% of art. 20 (PDF p. 88), which absorb the lower.
  C: 2,381.95 / 173 = 13.768497: 162.47, 206.53; 190.01, 217.54;
- legno art. 27 (PDF p. 18): "Non si considera festivo il lavoro prestato nei
  giorni di domenica dai lavoratori che godono del riposo compensativo": 30%,
  at night 50%, on minimum and contingenza, the hour on the whole pay (2010
  art. 112, PDF p. 137).  AC2: 2,526.29 / 174 = 14.518908 and 2,515.96 / 174 =
  14.459540: 188.57, 217.49.

Ordinary hours, the premium alone on the monthly pay: Confapi, Confimi 10%
(row d), 10.43 and 11.98; pelli 45%, 41.62; lapidei 12%, 12.28 and 12.64;
vetro 10%, 11.01, and 38% in shifts, 41.86; legno none.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import Weekday
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_SUNDAY = date(2026, 11, 8)
_LEVELS = {
    "metalmeccanico-confapi": "5",
    "metalmeccanico-confimi-pmi": "7",
    "metalmeccanica-cooperative": "C3",
    "calzaturiero-assocalzaturifici": "3",
    "pelli-cuoio-industria-assopellettieri": "4",
    "tessile-smi": "4",
    "lapidei-industria": "CS",
    "materiali-costruzione-lapidei-confapi": "4",
    "vetro-meccanizzato-assovetro": "C",
    "legno-arredamento-federlegno": "AC2",
}


def _month(
    ccnl: str,
    event: OvertimeEvent | HolidayWorkEvent,
    roles: frozenset[str] = frozenset(),
    rest: Weekday = Weekday.TUESDAY,
) -> PeriodResult:
    return run(
        "regular",
        11,
        ccnl=ccnl,
        events=(event,),
        weekly_rest_day=rest,
        employment={"level_code": _LEVELS[ccnl], "roles": roles},
    )


def _paid(result: PeriodResult) -> Decimal:
    return sum((i.amount for i in result.pay_items if "_evt0" in i.item_id), Decimal(0))


@pytest.mark.parametrize(
    ("ccnl", "day", "night", "night_shift"),
    [
        pytest.param(ccnl, *amounts, id=ccnl)
        for ccnl, *amounts in (
            ("metalmeccanico-confapi", "176.06", "202.15", "195.62"),
            ("metalmeccanico-confimi-pmi", "202.20", "232.16", "224.67"),
            ("metalmeccanica-cooperative", "172.97", "198.60", "192.19"),
            ("calzaturiero-assocalzaturifici", "167.88", "179.07", "179.07"),
            ("pelli-cuoio-industria-assopellettieri", "173.43", "196.56", "196.56"),
            ("tessile-smi", "180.45", "186.05", "186.05"),
            ("lapidei-industria", "197.49", "197.49", "197.49"),
            ("materiali-costruzione-lapidei-confapi", "166.24", "191.82", "191.82"),
            ("vetro-meccanizzato-assovetro", "162.47", "206.53", "217.54"),
            ("legno-arredamento-federlegno", "188.57", "217.49", "217.49"),
        )
    ],
)
def test_the_overtime_of_a_sunday(
    ccnl: str, day: str, night: str, night_shift: str
) -> None:
    """Ten hours by day, at night, and at night in shifts."""
    ten = Decimal(10)
    kinds = (OvertimeKind.SUNDAY, OvertimeKind.NIGHT_SUNDAY)
    paid = [_paid(_month(ccnl, OvertimeEvent(_SUNDAY, ten, kind=k))) for k in kinds]
    shift = OvertimeEvent(_SUNDAY, ten, kind=kinds[1], in_periodic_shift=True)
    paid.append(_paid(_month(ccnl, shift)))
    assert paid == [Decimal(day), Decimal(night), Decimal(night_shift)]


@pytest.mark.parametrize(
    ("ccnl", "day", "night"),
    [
        pytest.param(ccnl, *amounts, id=ccnl)
        for ccnl, *amounts in (
            ("metalmeccanico-confapi", "176.06", "202.15"),
            ("metalmeccanico-confimi-pmi", "202.20", "232.16"),
            ("metalmeccanica-cooperative", "172.97", "198.60"),
        )
    ],
)
def test_the_overtime_of_a_holiday_with_a_rest(ccnl: str, day: str, night: str) -> None:
    """Rows f) and m) name no day: the same rates on 1 November."""
    kinds = (
        OvertimeKind.HOLIDAY_COMPENSATORY_REST,
        OvertimeKind.NIGHT_HOLIDAY_COMPENSATORY_REST,
    )
    events = [OvertimeEvent(date(2026, 11, 1), Decimal(10), kind=k) for k in kinds]
    paid = [_paid(_month(ccnl, event)) for event in events]
    assert paid == [Decimal(day), Decimal(night)]


@pytest.mark.census("vetro-meccanizzato-assovetro")
def test_the_glass_shift_worker_has_the_sunday_premium_by_day() -> None:
    """38% absorbs the 18%: 10 x 13.768497 x 1.38 = 190.01."""
    event = OvertimeEvent(
        _SUNDAY, Decimal(10), kind=OvertimeKind.SUNDAY, in_periodic_shift=True
    )
    assert _paid(_month("vetro-meccanizzato-assovetro", event)) == Decimal("190.01")


@pytest.mark.parametrize(
    ("ccnl", "amount"),
    [
        pytest.param(ccnl, amount, id=ccnl)
        for ccnl, amount in (
            ("metalmeccanico-confapi", "10.43"),
            ("metalmeccanico-confimi-pmi", "11.98"),
            ("pelli-cuoio-industria-assopellettieri", "41.62"),
            ("lapidei-industria", "12.64"),
            ("materiali-costruzione-lapidei-confapi", "12.28"),
            ("vetro-meccanizzato-assovetro", "11.01"),
            ("legno-arredamento-federlegno", "0.00"),
        )
    ],
)
def test_the_ordinary_hours_of_a_sunday(ccnl: str, amount: str) -> None:
    """Eight hours of the week worked: the premium alone."""
    event = HolidayWorkEvent(_SUNDAY, hours=Decimal(8), kind=HolidayWorkKind.SUNDAY)
    assert _paid(_month(ccnl, event)) == Decimal(amount)


@pytest.mark.census("vetro-meccanizzato-assovetro")
def test_the_ordinary_hours_of_a_glass_shift_worker() -> None:
    """Art. 20: 8 x 13.768497 x 38% = 41.86."""
    event = HolidayWorkEvent(_SUNDAY, hours=Decimal(8), kind=HolidayWorkKind.SUNDAY)
    roles = frozenset({"turnista"})
    result = _month("vetro-meccanizzato-assovetro", event, roles)
    assert _paid(result) == Decimal("41.86")


@pytest.mark.census("materiali-costruzione-lapidei-confapi")
def test_the_day_of_the_rest_is_a_festive_day() -> None:
    """Art. 21: eight hours on the Tuesday, 8 x 12.047414 x 1.50 = 153.45."""
    event = HolidayWorkEvent(
        date(2026, 11, 10), hours=Decimal(8), kind=HolidayWorkKind.REST_DAY
    )
    result = _month("materiali-costruzione-lapidei-confapi", event)
    assert _paid(result) == Decimal("153.45")


@pytest.mark.census("metalmeccanico-confapi")
def test_the_kind_stated_on_the_weekly_rest_day() -> None:
    """The run rests on Sunday: 35% as sent, with the notice that names 55%."""
    event = OvertimeEvent(_SUNDAY, Decimal(10), kind=OvertimeKind.SUNDAY)
    result = _month("metalmeccanico-confapi", event, rest=Weekday.SUNDAY)
    (notice,) = [
        i for i in result.issues if i.code == "sunday_overtime_on_the_weekly_rest_day"
    ]
    assert _paid(result) == Decimal("176.06")
    assert "send kind rest_day" in notice.message
