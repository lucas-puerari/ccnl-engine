"""Chimica-farmaceutica art. 3 D 17: the part time of the Saturday and the Sunday.

Text of 19 July 2018 (PDF 614506cd0a95, pp. 24-25): "alle quote ordinarie degli elementi
retributivi di cui ai punti 1) e 2) dell'art. 14, calcolate secondo i criteri previsti
dal punto 5 [...], andrà applicata la maggiorazione del 35%.  Nel
caso di prestazione in orario di lavoro notturno la maggiorazione sarà elevata al 50%.
Sulle quote orarie relative a prestazioni eccedenti le 20 ore sarà applicata una
maggiorazione aggiuntiva pari al 30%.  Per le prestazioni [...] in giornata festiva
coincidente con il sabato e con la domenica [...] una maggiorazione aggiuntiva pari,
rispettivamente, al 35% e al 100%".

Sixteen hours of 40 of a D1 at 2,420.26: 968.10 a month, 35% 338.84, and 968.10 x 68 /
2,100 = 31.35 in place of the hours of reduction (point 20).  An hour is 13.83006.

DECLARED READING: the 35% stands for the premiums of the Saturday, the Sunday and the
night of the others.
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
)
from italian_payroll_engine.inputs import WeeklyHours, WorkerCategory
from tests.knowledge.italian_payroll_engine.chimica_cases import month

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_RESTED = HolidayWorkKind.NIGHT_HOLIDAY_COMPENSATORY_REST
_ROLES = {"roles": frozenset({"part_time_fine_settimana"})}


def _at_night(day: date, kind: HolidayWorkKind) -> HolidayWorkEvent:
    return HolidayWorkEvent(day, hours=Decimal(8), kind=kind)


def _facts(weekly: int) -> dict[str, object]:
    return {
        **_ROLES,
        "weekly_hours": WeeklyHours(Decimal(weekly)),
        "full_time_weekly_hours": WeeklyHours(Decimal(40)),
    }


@pytest.mark.parametrize(
    ("level", "sector", "weekly", "premium", "reduction"),
    [
        ("D1", None, 16, "338.84", "31.35"),
        ("D1", None, 24, "580.86", "47.02"),
        ("A1", None, 16, "493.99", "43.24"),
        ("D1", "abrasivi", 16, "303.31", "26.72"),
    ],
    ids=["D1", "past-20", "A1", "abrasivi"],
)
def test_the_month(
    level: str, sector: str | None, weekly: int, premium: str, reduction: str
) -> None:
    """24 hours: 35% and 30% on four of them, 40% of 1,452.16.  A1: with the EAR."""
    category = WorkerCategory.QUADRO if level == "A1" else WorkerCategory.IMPIEGATO
    plain = month(9, level, sector, employment={"category": category})
    facts = {**_facts(weekly), "category": category}
    paid = month(9, level, sector, employment=facts)

    share = plain.period_gross * weekly / 40
    added = paid.period_gross - share.quantize(Decimal("0.01"))
    assert added == Decimal(premium) + Decimal(reduction)
    december = month(12, level, sector, kind="thirteenth", employment=facts)
    assert december.period_gross == paid.period_gross - Decimal(reduction)


@pytest.mark.parametrize(
    ("number", "event", "amount"),
    [
        (9, NightShiftEvent(date(2026, 9, 5), hours=Decimal(8)), "16.60"),
        (
            9,
            HolidayWorkEvent(
                date(2026, 9, 6), hours=Decimal(8), kind=HolidayWorkKind.SUNDAY
            ),
            "0",
        ),
        (8, HolidayWorkEvent(date(2026, 8, 15), hours=Decimal(8)), "38.72"),
        (11, HolidayWorkEvent(date(2026, 11, 1), hours=Decimal(8)), "110.64"),
        (9, _at_night(date(2026, 9, 6), HolidayWorkKind.NIGHT_SUNDAY), "16.60"),
        (8, _at_night(date(2026, 8, 15), HolidayWorkKind.NIGHT_HOLIDAY), "55.32"),
        (11, _at_night(date(2026, 11, 1), HolidayWorkKind.NIGHT_HOLIDAY), "127.24"),
        (11, _at_night(date(2026, 11, 1), _RESTED), "127.24"),
    ],
    ids=[
        "night",
        "sunday",
        "holiday-saturday",
        "holiday-sunday",
        "sunday-night",
        "holiday-saturday-night",
        "holiday-sunday-night",
        "holiday-sunday-night-with-a-rest",
    ],
)
def test_the_ordinary_hours(
    number: int,
    event: NightShiftEvent | HolidayWorkEvent,
    amount: str,
) -> None:
    """Eight hours: 15% to reach the 50%, nothing, 35% and 100%.

    The night of a holiday adds the two: 50% of a Saturday, 115% of a Sunday.
    """
    result = month(number, events=(event,), employment=_facts(16))
    paid = sum(
        (i.amount for i in result.pay_items if i.item_id.endswith("_evt0")), Decimal(0)
    )

    assert paid == Decimal(amount)


@pytest.mark.parametrize(
    ("day", "kind", "before", "amount"),
    [
        (date(2026, 9, 5), OvertimeKind.WEEKDAY, 16, "74.68"),
        (date(2026, 9, 5), OvertimeKind.WEEKDAY, 20, "91.28"),
        (date(2026, 9, 5), OvertimeKind.NIGHT, 16, "82.98"),
        (date(2026, 9, 5), OvertimeKind.NIGHT, 20, "99.58"),
        (date(2026, 8, 15), OvertimeKind.HOLIDAY, 16, "94.04"),
        (date(2026, 11, 1), OvertimeKind.HOLIDAY, 16, "130.00"),
        (date(2026, 8, 15), OvertimeKind.NIGHT_HOLIDAY, 16, "102.34"),
        (date(2026, 11, 1), OvertimeKind.NIGHT_HOLIDAY, 16, "138.30"),
        (date(2026, 11, 1), OvertimeKind.HOLIDAY, 20, "146.60"),
    ],
    ids=[
        "to-20",
        "past-20",
        "night",
        "night-past-20",
        "holiday",
        "holiday-sunday",
        "holiday-night",
        "holiday-sunday-night",
        "holiday-sunday-past-20",
    ],
)
def test_the_extra_hours(
    day: date, kind: OvertimeKind, before: int, amount: str
) -> None:
    """Four hours, 55.3202: 35%, 65%, 50%, 80%; on a holiday 35 or 100 points more.

    The Saturday 15 August is at 70%, by night 85%; the Sunday 1 November at
    135%, by night 150%, past the 20 hours 165%.
    """
    event = OvertimeEvent(
        day, Decimal(4), kind=kind, weekly_hours_before=Decimal(before)
    )
    result = month(day.month, events=(event,), employment=_facts(16))
    (paid,) = (i.amount for i in result.pay_items if i.item_id.endswith("_evt0"))

    assert paid == Decimal(amount)
