"""Chimica affini PMI art. 16 C (CCNL 17 December 2009, PDF p. 137), discontinui.

"Le ore prestate oltre l'orario contrattuale degli altri lavoratori saranno
compensate con quote orarie di retribuzione normale se non eccedono l'orario
settimanale di 48 ore, e con quote orarie maggiorate del 10% se comprese fra questo
limite e le 60 ore settimanali.  Le ore prestate oltre le 10 giornaliere o le 60
settimanali [...] delle percentuali per lavoro straordinario di cui all'art. 17", 30%.
The others have 37.5.
"Ai fini del trattamento economico per festività, ferie e 13ª mensilità sarà tenuto
conto della normale retribuzione percepita dal discontinuo in relazione al proprio
orario".

Level B, 1,830.43 in September 2026, one scatto of 11.88 after two years:

- 48 hours, 48 / 37.5 = 1.28: 2,342.95 and 15.21; 45 hours, 1.2: 2,196.52, 14.26;
- the hour is the same, 1,830.43 / 175 = 10.4596: past the 48th in the week 11.51,
  from the 46th to the 48th of who has 45 hours 10.46, past the 60th 13.60, past the
  tenth of the day 13.60, and 13.60 once when both are past;
- the 13th of a whole year at 48 hours is 2,342.95; 25 April 2027, a Sunday, is
  1,878.58 x 1.28 / 25 = 96.18.

"Per i guardiani notturni [...] si riconosce una maggiorazione del 10% da calcolare
sulla paga oraria di fatto": eight hours, 8 x 10.4596 x 10% = 8.37, and 41.84 at the
50% of art. 17 for who is no guardian.

On a holiday or a Sunday at night, art. 17 (PDF p. 140): "Le percentuali di cui
trattasi non sono cumulabili dovendosi intendere che la maggiore assorbe la minore":
50% once, 41.84, with the hours of a holiday on top, 83.68.  The 10% of the guardian
is of art. 16: DECLARED READING, 50% + 10% = 50.21 on a holiday and 30% + 10% =
33.47 on a Sunday; the other reading is 41.84 and 25.10.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as _run

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

run = partial(
    _run, ccnl="chimica-affini-pmi-unionchimica", level="B", hired=date(2026, 1, 1)
)
_ROLE = frozenset({"discontinuo"})


@pytest.mark.parametrize(
    ("week", "roles", "minimo", "scatto"),
    [
        ((48, 48), _ROLE, "2342.95", "15.21"),
        ((45, 45), _ROLE, "2196.52", "14.26"),
        ((24, 48), _ROLE, "1171.48", "7.61"),
        (None, _ROLE, "1830.43", "11.88"),
        ((48, 48), frozenset(), "1830.43", "11.88"),
    ],
    ids=["48", "45", "half-of-48", "no-week", "other-worker"],
)
def test_the_month_follows_the_week(
    week: tuple[int, int] | None, roles: frozenset[str], minimo: str, scatto: str
) -> None:
    """The minimo and the scatto, times the hours over 37.5."""
    month = run(9, week=week, roles=roles, hired=date(2024, 6, 1))

    assert paid(month, "base_salary_2026-09-regular") == Decimal(minimo)
    assert paid(month, "seniority_2026-09-regular") == Decimal(scatto)


@pytest.mark.parametrize(
    ("week", "in_week", "in_day", "amount"),
    [
        (45, 45, 9, "10.46"),
        (48, 48, 9, "11.51"),
        (48, 60, 9, "13.60"),
        (48, 50, 10, "13.60"),
        (48, 61, 10, "13.60"),
    ],
    ids=["within-48", "past-48", "past-60", "eleventh-of-the-day", "both"],
)
def test_the_hour_past_the_normal_week(
    week: int, in_week: int, in_day: int, amount: str
) -> None:
    """One hour, after ``in_week`` of the week and ``in_day`` of the day."""
    hour = OvertimeEvent(
        date(2026, 9, 10),
        Decimal(1),
        weekly_hours_before=Decimal(in_week),
        daily_hours_before=Decimal(in_day),
    )

    month = run(9, hour, week=(week, week), roles=_ROLE)
    assert paid(month, "_evt0") == Decimal(amount)


def test_the_thirteenth_and_a_holiday_follow_the_week() -> None:
    """December 2026 and 25 April 2027 at 48 hours."""
    at_48 = partial(run, week=(48, 48), roles=_ROLE)
    thirteenth = at_48(12, thirteenth=True)

    assert paid(thirteenth, "base_salary_2026-12-thirteenth") == Decimal("2342.95")
    holiday = at_48(4, year=2027)
    amounts = [
        i.amount for i in holiday.pay_items if i.item_id.startswith("sunday_holiday_")
    ]
    assert amounts == [Decimal("96.18")]


@pytest.mark.parametrize(
    ("roles", "amount"),
    [(frozenset({"guardiano"}), "8.37"), (frozenset(), "41.84")],
    ids=["guardian", "other-worker"],
)
def test_the_night_of_a_guardian(roles: frozenset[str], amount: str) -> None:
    """Eight ordinary hours at night."""
    night = NightShiftEvent(date(2026, 9, 10), hours=Decimal(8))

    assert paid(run(9, night, roles=roles), "_evt0") == Decimal(amount)


@pytest.mark.parametrize(
    ("roles", "kind", "amount"),
    [
        (frozenset({"guardiano"}), HolidayWorkKind.NIGHT_HOLIDAY, "50.21"),
        (frozenset({"guardiano"}), HolidayWorkKind.NIGHT_SUNDAY, "33.47"),
        (frozenset(), HolidayWorkKind.NIGHT_HOLIDAY, "41.84"),
        (frozenset(), HolidayWorkKind.NIGHT_SUNDAY, "41.84"),
    ],
    ids=["guardian-holiday", "guardian-sunday", "other-holiday", "other-sunday"],
)
def test_the_night_of_a_holiday_or_a_sunday(
    roles: frozenset[str], kind: HolidayWorkKind, amount: str
) -> None:
    """Eight hours on 8 December 2026 or on Sunday the 13th, in one event."""
    holiday = kind is HolidayWorkKind.NIGHT_HOLIDAY
    event = HolidayWorkEvent(
        date(2026, 12, 8 if holiday else 13), hours=Decimal(8), kind=kind
    )
    month = run(12, event, roles=roles)

    assert paid(month, "_evt0") == Decimal(amount)
    assert paid(month, "_evt0_hours") == Decimal("83.68" if holiday else 0)


def test_two_events_for_the_hours_of_a_guardian_give_the_same() -> None:
    """The holiday, 41.84, and the night, 8.37: 50.21."""
    day = date(2026, 12, 8)
    month = run(
        12,
        HolidayWorkEvent(day, hours=Decimal(8)),
        NightShiftEvent(day, hours=Decimal(8)),
        roles=frozenset({"guardiano"}),
    )

    assert paid(month, "_evt0") + paid(month, "_evt1") == Decimal("50.21")
