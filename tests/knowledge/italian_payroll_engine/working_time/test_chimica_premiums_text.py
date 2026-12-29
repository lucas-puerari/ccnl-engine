"""Chimica: the premiums of art. 9 in the four sectors, and what enters the TFR.

Text of 19 July 2018.  September 2026, 8 hours of ordinary work or 2 of
overtime; the hour is the monthly pay over 175 (PDF p. 71), 173 for the Abrasivi
(p. 72): D1 2,420.26 / 175 = 13.8301; Fibre 2,356.26 / 175 = 13.4643; Abrasivi
2,166.50 / 173 = 12.5231; level D of the Lubrificanti e GPL 2,485 / 175 = 14.20.

- General table (pp. 49-52): two hours at 5, 10, 25, 35% are 29.04, 30.43,
  34.58, 37.34; night 50, 60, 75%: 41.49, 44.26, 48.41; festive 50, 70%: 41.49,
  47.02; festive at night 50, 70, 75% (p. 52): 41.49, 47.02, 48.41.  Eight hours:
  holiday 150% 165.96, or 50% alone with a rest 55.32 (p. 55); Sunday 50% 55.32,
  33% on the 3x7 36.51; night 50% 55.32; day shift 4% 4.43; night shift 34%
  37.62, 46% on the 3x7 50.89, and 13.50 in cifra: 51.12 and 64.39.
- Fibre: the night shift is 34% of 107.71 = 36.62 and 5.00 (p. 51): 41.62.
- Abrasivi (pp. 211-213): over 40 hours 26% 31.56; operai over 48 and impiegati
  over 44 30% 32.56; night 55, 70, 70%: 38.82, 42.58, 42.58; festive 55 and 70%;
  Sunday with rest 12% 12.02, on the day shifts 20% 20.04; holiday, 100.18
  and 50%, 150.27; "la maggiore assorbe la minore" (p. 212): Sunday at night 45%
  (12% for a night watchman, whose night is 10%), holiday at night 150%, or 50%
  alone with a rest 50.09, on shifts too; night 45% 45.08; night shift 35% 35.06,
  of two shifts 20% 20.04, of the 3x7 45% 45.08; day hours of two shifts 1.5% 1.50.
- Lubrificanti e GPL (pp. 258-261): 5% 29.82, 30% 36.92; festive 60% 45.44,
  night 65% 46.86, both 70% 48.28; holiday 150% 170.40, at night 160% 181.76, on
  the 3x7 the 60% alone 68.16; night 50% 56.80; shift
  hours 2% 2.27, 6% 6.82, 15% on the 3x7 17.04; no premium on the hours of a
  multi-period programme (p. 49, footnote 1: the chapter replaces art. 9).

TFR (art. 42, p. 98): a closed list, with the "indennità di turno" and without
overtime, night, festive pay and the elemento perequativo.  The quota is the
pay over 13.5, less the 0.50% of art. 3 L. 297/1982 on the whole pay in euros:
for the 3x7 night shift of D1 (2,420.26 + 50.89) / 13.5 - 2,485 x 0.5% = 170.62;
with the day shift 2,424.69 / 13.5 - 12.125 = 167.48; with two hours of overtime
2,420.26 / 13.5 - 2,451 x 0.5% = 167.02; with a night out of shifts 179.279 -
12.38 = 166.90; Abrasivi 2,211.58 / 13.5 - 11.06 = 152.76; Lubrificanti e GPL
2,944.73, with the 18.5% of the 3x7, / 13.5 - 2,962 x 0.5% = 203.32.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import cache
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import MissingRuleError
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
from tests.knowledge.italian_payroll_engine.turismo_cases import amount

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_DAY = date(2026, 9, 10)
_CYCLE = frozenset({"turno_3x7"})
_O = OvertimeKind
_H = HolidayWorkKind


@cache
def _plain(
    level: str, sector: str | None, category: str, roles: frozenset[str]
) -> PeriodResult:
    return month(9, level, sector, employment={"category": category, "roles": roles})


def _paid(
    event: WorkEvent,
    level: str = "D1",
    sector: str | None = None,
    *,
    category: str = "operaio",
    roles: frozenset[str] = frozenset(),
) -> Decimal:
    """Return what ``event`` adds to the gross of September 2026.

    Returns:
        The gross with the event less the gross without it.
    """
    worked = month(
        9,
        level,
        sector,
        events=(event,),
        employment={"category": category, "roles": roles},
    )
    return worked.period_gross - _plain(level, sector, category, roles).period_gross


def _overtime(kind: OvertimeKind, before: str | None = None) -> OvertimeEvent:
    return OvertimeEvent(
        event_date=_DAY,
        hours=Decimal(2),
        kind=kind,
        weekly_hours_before=None if before is None else Decimal(before),
    )


def _shift(kind: ShiftKind, service: str | None = None) -> ShiftWorkEvent:
    return ShiftWorkEvent(event_date=_DAY, hours=Decimal(8), kind=kind, service=service)


def _holiday(kind: HolidayWorkKind) -> HolidayWorkEvent:
    return HolidayWorkEvent(event_date=_DAY, hours=Decimal(8), kind=kind)


_NIGHT = NightShiftEvent(event_date=_DAY, hours=Decimal(8))


@pytest.mark.parametrize(
    ("kind", "before", "paid"),
    [
        pytest.param(_O.WEEKDAY, "37.75", "29.04", id="excess-5"),
        pytest.param(_O.WEEKDAY, "40", "30.43", id="day-10"),
        pytest.param(_O.WEEKDAY, "44", "34.58", id="day-25"),
        pytest.param(_O.WEEKDAY, "48", "37.34", id="day-35"),
        pytest.param(_O.NIGHT, "40", "41.49", id="night-50"),
        pytest.param(_O.NIGHT, "44", "44.26", id="night-60"),
        pytest.param(_O.NIGHT, "48", "48.41", id="night-75"),
        pytest.param(_O.HOLIDAY, "40", "41.49", id="festive-50"),
        pytest.param(_O.HOLIDAY, "44", "47.02", id="festive-70"),
        pytest.param(_O.NIGHT_HOLIDAY, "40", "41.49", id="festive-night-50"),
        pytest.param(_O.NIGHT_HOLIDAY, "44", "47.02", id="festive-night-70"),
        pytest.param(_O.NIGHT_HOLIDAY, "48", "48.41", id="festive-night-75"),
    ],
)
def test_the_overtime_of_the_general_table(
    kind: OvertimeKind, before: str, paid: str
) -> None:
    """Two hours of a D1 after the hours of the week in ``before``."""
    assert _paid(_overtime(kind, before)) == Decimal(paid)


@pytest.mark.parametrize(
    ("event", "roles", "paid"),
    [
        pytest.param(_holiday(_H.HOLIDAY), frozenset(), "165.96", id="holiday"),
        pytest.param(
            _holiday(_H.HOLIDAY_COMPENSATORY_REST), frozenset(), "55.32", id="rest"
        ),
        pytest.param(_holiday(_H.SUNDAY), frozenset(), "55.32", id="sunday"),
        pytest.param(_holiday(_H.SUNDAY), _CYCLE, "36.51", id="sunday-3x7"),
        pytest.param(_NIGHT, frozenset(), "55.32", id="night"),
        pytest.param(_shift(ShiftKind.DAY), frozenset(), "4.43", id="day-shift"),
        pytest.param(_shift(ShiftKind.NIGHT), frozenset(), "51.12", id="night-shift"),
        pytest.param(_shift(ShiftKind.NIGHT), _CYCLE, "64.39", id="night-shift-3x7"),
    ],
)
def test_the_ordinary_hours_of_the_general_table(
    event: WorkEvent, roles: frozenset[str], paid: str
) -> None:
    """Eight hours of a D1: the premium, with the hours only on a holiday."""
    assert _paid(event, roles=roles) == Decimal(paid)


def test_a_shift_on_a_sunday_adds_the_two_premiums() -> None:
    """Art. 9 D (p. 50): 37.62 + 13.50 of the night shift and 55.32 of the 50%."""
    both = (_shift(ShiftKind.NIGHT), _holiday(_H.SUNDAY))
    employment = {"category": "operaio", "roles": frozenset[str]()}
    result = month(9, events=both, employment=employment)

    assert result.period_gross == Decimal("2420.26") + Decimal("106.44")


def test_the_night_shift_of_the_fibre_has_its_own_amount() -> None:
    """36.62 of the 34% and 5 EUR for eight hours, not 13.50 (p. 51)."""
    assert _paid(_shift(ShiftKind.NIGHT), sector="fibre") == Decimal("41.62")


@pytest.mark.parametrize(
    ("category", "kind", "before", "paid"),
    [
        pytest.param("operaio", _O.WEEKDAY, "40", "31.56", id="operai-26"),
        pytest.param("operaio", _O.WEEKDAY, "44", "31.56", id="operai-44-26"),
        pytest.param("operaio", _O.WEEKDAY, "48", "32.56", id="operai-48-30"),
        pytest.param("impiegato", _O.WEEKDAY, "40", "31.56", id="impiegati-26"),
        pytest.param("impiegato", _O.WEEKDAY, "44", "32.56", id="impiegati-44-30"),
        pytest.param("operaio", _O.NIGHT, "40", "38.82", id="operai-night-55"),
        pytest.param("operaio", _O.NIGHT, "48", "42.58", id="operai-night-70"),
        pytest.param("impiegato", _O.NIGHT, None, "42.58", id="impiegati-night-70"),
        pytest.param("operaio", _O.HOLIDAY, None, "38.82", id="operai-festive-55"),
        pytest.param("impiegato", _O.HOLIDAY, None, "42.58", id="impiegati-festive"),
    ],
)
def test_the_overtime_of_the_abrasivi(
    category: str, kind: OvertimeKind, before: str | None, paid: str
) -> None:
    """Two hours of a D1 at 12.5231, by category (pp. 211-212)."""
    event = _overtime(kind, before)

    assert _paid(event, sector="abrasivi", category=category) == Decimal(paid)


@pytest.mark.parametrize(
    ("event", "roles", "paid"),
    [
        pytest.param(_holiday(_H.SUNDAY), frozenset(), "12.02", id="sunday"),
        pytest.param(_NIGHT, frozenset(), "45.08", id="night"),
        pytest.param(_shift(ShiftKind.DAY), frozenset(), "1.50", id="two-shifts-day"),
        pytest.param(_shift(ShiftKind.NIGHT), frozenset(), "35.06", id="three-shifts"),
        pytest.param(
            _shift(ShiftKind.NIGHT, "due_turni"), frozenset(), "20.04", id="two-shifts"
        ),
        pytest.param(_shift(ShiftKind.NIGHT), _CYCLE, "45.08", id="cycle"),
        pytest.param(_holiday(_H.HOLIDAY), frozenset(), "150.27", id="holiday"),
        pytest.param(_holiday(_H.HOLIDAY), _CYCLE, "150.27", id="holiday-cycle"),
        pytest.param(_holiday(_H.SUNDAY), _CYCLE, "20.04", id="sunday-day-shifts"),
        pytest.param(
            _holiday(_H.NIGHT_SUNDAY), frozenset(), "45.08", id="sunday-night"
        ),
        pytest.param(
            _holiday(_H.NIGHT_SUNDAY), _CYCLE, "45.08", id="sunday-night-cycle"
        ),
        pytest.param(
            _holiday(_H.NIGHT_HOLIDAY), frozenset(), "150.27", id="holiday-night"
        ),
        pytest.param(
            _holiday(_H.NIGHT_HOLIDAY), _CYCLE, "150.27", id="holiday-night-cycle"
        ),
        pytest.param(
            _holiday(_H.NIGHT_HOLIDAY_COMPENSATORY_REST),
            frozenset(),
            "50.09",
            id="holiday-night-with-a-rest",
        ),
        pytest.param(
            _holiday(_H.NIGHT_SUNDAY),
            frozenset({"guardiano"}),
            "12.02",
            id="sunday-night-of-a-watchman",
        ),
    ],
)
def test_the_ordinary_hours_of_the_abrasivi(
    event: WorkEvent, roles: frozenset[str], paid: str
) -> None:
    """Eight hours of a D1 at 12.5231 (p. 211)."""
    assert _paid(event, sector="abrasivi", roles=roles) == Decimal(paid)


@pytest.mark.parametrize("category", ["impiegato", "operaio"])
def test_the_sunday_of_the_qualifiche_speciali_of_the_abrasivi(category: str) -> None:
    """Point 7 of p. 212, "solo per le qualifiche speciali": 12% by the role."""
    roles = frozenset({"qualifica_speciale"})
    event = _holiday(_H.SUNDAY)

    paid = _paid(event, sector="abrasivi", category=category, roles=roles)

    assert paid == Decimal("12.02")


@pytest.mark.parametrize(
    ("kind", "before", "paid"),
    [
        pytest.param(_O.WEEKDAY, "37.75", "29.82", id="excess-5"),
        pytest.param(_O.WEEKDAY, "40", "36.92", id="day-30"),
        pytest.param(_O.WEEKDAY, "48", "36.92", id="day-48-30"),
        pytest.param(_O.HOLIDAY, None, "45.44", id="festive-60"),
        pytest.param(_O.NIGHT, None, "46.86", id="night-65"),
        pytest.param(_O.NIGHT_HOLIDAY, None, "48.28", id="festive-night-70"),
        pytest.param(_O.MULTIWEEK, None, "0.00", id="programme"),
    ],
)
def test_the_overtime_of_the_lubrificanti(
    kind: OvertimeKind, before: str | None, paid: str
) -> None:
    """Two hours of a level D at 14.20 (p. 258)."""
    assert _paid(_overtime(kind, before), "D", "lubrificanti") == Decimal(paid)


@pytest.mark.parametrize(
    ("level", "sector", "category"),
    [
        ("B1", None, "impiegato"),
        ("A1", "abrasivi", "quadro"),
        ("A", "lubrificanti", "impiegato"),
    ],
    ids=["chimica", "abrasivi", "lubrificanti"],
)
def test_the_direttivi_have_no_overtime(
    level: str, sector: str | None, category: str
) -> None:
    """Art. 21 (p. 78): no rate of the CCNL, the caller states what is agreed."""
    with pytest.raises(MissingRuleError):
        _paid(_overtime(_O.WEEKDAY, "40"), level, sector, category=category)


@pytest.mark.parametrize(
    ("event", "roles", "paid"),
    [
        pytest.param(_holiday(_H.HOLIDAY), frozenset(), "170.40", id="holiday"),
        pytest.param(_holiday(_H.HOLIDAY), _CYCLE, "56.80", id="holiday-3x7"),
        pytest.param(_NIGHT, frozenset(), "56.80", id="night"),
        pytest.param(_shift(ShiftKind.DAY), frozenset(), "2.27", id="day-shift"),
        pytest.param(_shift(ShiftKind.DAY), _CYCLE, "2.27", id="day-shift-3x7"),
        pytest.param(_shift(ShiftKind.NIGHT), frozenset(), "6.82", id="night-shift"),
        pytest.param(_shift(ShiftKind.NIGHT), _CYCLE, "17.04", id="night-shift-3x7"),
        pytest.param(
            _holiday(_H.NIGHT_HOLIDAY), frozenset(), "181.76", id="holiday-night"
        ),
        pytest.param(
            _holiday(_H.NIGHT_HOLIDAY), _CYCLE, "68.16", id="holiday-night-3x7"
        ),
    ],
)
def test_the_ordinary_hours_of_the_lubrificanti(
    event: WorkEvent, roles: frozenset[str], paid: str
) -> None:
    """Eight hours of a level D at 14.20 (pp. 258-261)."""
    assert _paid(event, "D", "lubrificanti", roles=roles) == Decimal(paid)


@pytest.mark.parametrize(
    ("event", "sector", "level", "roles", "quota"),
    [
        pytest.param(_shift(ShiftKind.NIGHT), None, "D1", _CYCLE, "170.62", id="shift"),
        pytest.param(_shift(ShiftKind.DAY), None, "D1", _CYCLE, "167.48", id="day"),
        pytest.param(
            _overtime(_O.WEEKDAY), None, "D1", _CYCLE, "167.02", id="overtime"
        ),
        pytest.param(_NIGHT, None, "D1", _CYCLE, "166.90", id="night"),
        pytest.param(
            _shift(ShiftKind.NIGHT), "abrasivi", "D1", _CYCLE, "152.76", id="abrasivi"
        ),
        pytest.param(
            _shift(ShiftKind.NIGHT), "lubrificanti", "D", _CYCLE, "203.32", id="lub"
        ),
    ],
)
def test_the_tfr_takes_the_shift_premium_alone(
    event: WorkEvent, sector: str | None, level: str, roles: frozenset[str], quota: str
) -> None:
    """The quota of September: see the head of the file for each sum."""
    employment = {"category": "operaio", "roles": roles}
    result = month(9, level, sector, events=(event,), employment=employment)

    assert _tfr(result) == Decimal(quota)


def test_the_elemento_perequativo_stays_out_of_the_tfr() -> None:
    """2,420.26 / 13.5 less 0.5% of 2,451: 179.279 - 12.255 = 167.02."""
    result = month(9, employer={"second_level_premium": False})

    assert result.period_gross == Decimal("2451.26")
    assert _tfr(result) == Decimal("167.02")


@pytest.mark.parametrize(
    ("level", "sector", "code", "monthly"),
    [
        ("Q1", "lubrificanti", "EAR", "180.00"),
        ("Q2", "lubrificanti", "EAR", "158.00"),
        ("A1", None, "EAR", "190.00"),
        ("B1", None, "EAR", "100.00"),
    ],
)
def test_the_ear_of_each_month(
    level: str, sector: str | None, code: str, monthly: str
) -> None:
    """P. 70 (quadri A 190, B 100) and p. 269 (Q1 180, Q2 158)."""
    result = month(9, level, sector)

    assert amount(result, f"allowance_{code}_2026-09-regular") == Decimal(monthly)


def test_the_c3_of_the_abrasivi_has_the_perequativo() -> None:
    """31 EUR a month, category C of the Abrasivi (p. 132)."""
    result = month(9, "C3", "abrasivi", employer={"second_level_premium": False})

    paid = amount(result, "allowance_ELEMENTO_PEREQUATIVO_2026-09-regular")
    assert paid == Decimal("31.00")


def test_the_shift_hours_of_the_lubrificanti_add_to_the_other_premiums() -> None:
    """The 15% is paid "inoltre" (p. 261), out of the percentages of letter A.

    3x7: a holiday night 68.16 + 17.04; two hours of night overtime at 65%, 46.86,
    and two of shift, 2 x 14.20 x 15% = 4.26.
    """
    facts = {"category": "operaio", "roles": _CYCLE}
    plain = month(9, "D", "lubrificanti", employment=facts).period_gross
    night = _shift(ShiftKind.NIGHT)
    short = ShiftWorkEvent(night.event_date, hours=Decimal(2), kind=ShiftKind.NIGHT)

    def added(*events: WorkEvent) -> Decimal:
        paid = month(9, "D", "lubrificanti", events=events, employment=facts)
        return paid.period_gross - plain

    assert added(_holiday(_H.NIGHT_HOLIDAY), night) == Decimal("85.20")
    assert added(_overtime(_O.NIGHT), short) == Decimal("51.12")


def _tfr(result: PeriodResult) -> Decimal:
    return amount(result, "tfr_2026-09-regular")
