"""Chimica affini PMI: the flexible hours, the account of the hours, the rest moved.

Art. 12 of 2009 (pp. 116-118): up to 32 hours a year set by the Direzione, "Solo per
tali 32 ore verrà corrisposta la maggiorazione del 10%"; a weekly rest moved with less
than three days of notice "darà luogo al trattamento stabilito per lavoro festivo",
50%.  Conto ore (25 July 2013, pp. 5-6): the hours may be rested, and "nel mese di
competenza verranno corrisposte le relative maggiorazioni".

Level D, 2,267.00 / 175 = 12.9543 an hour:

- 4 hours of overtime from May 2026, 10%: 4 x 12.9543 x 1.10 = 57.00; rested, the
  premium alone, 5.18; half and half, 28.50 + 2.59;
- 4 flexible hours: 5.18, the hour is in the month;
- 8 hours of a rest day moved: 103.63 and 8 x 12.9543 x 0.50 = 51.82.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
    OvertimeKind,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as _run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

run = partial(
    _run,
    ccnl="chimica-affini-pmi-unionchimica",
    level="D",
    hired=date(2026, 1, 1),
    roles=frozenset(),
)
_DAY, _FOUR = date(2026, 9, 9), Decimal(4)


@pytest.mark.parametrize(
    ("events", "amounts"),
    [
        ([OvertimeEvent(_DAY, _FOUR)], ["57.00"]),
        ([OvertimeEvent(_DAY, _FOUR, banked=True)], ["5.18"]),
        (
            [
                OvertimeEvent(_DAY, Decimal(2)),
                OvertimeEvent(_DAY, Decimal(2), banked=True),
            ],
            ["28.50", "2.59"],
        ),
    ],
    ids=["paid", "rested", "half-and-half"],
)
def test_the_account_of_the_hours_pays_the_premium_in_the_month(
    events: list[WorkEvent], amounts: list[str]
) -> None:
    """An hour rested keeps its premium, whatever the option of the year."""
    month = run(9, *events)

    assert [paid(month, f"_evt{i}") for i in range(len(events))] == [
        Decimal(a) for a in amounts
    ]


@pytest.mark.parametrize(
    ("kind", "day"),
    [
        (OvertimeKind.MULTIWEEK, _DAY),
        (OvertimeKind.MULTIWEEK_SATURDAY, date(2026, 9, 12)),
    ],
    ids=["weekday", "saturday"],
)
def test_the_hours_set_by_the_direzione_take_the_premium_alone(
    kind: OvertimeKind, day: date
) -> None:
    """Shorter weeks give the hours back: the pay of the month holds them."""
    month = run(9, OvertimeEvent(day, _FOUR, kind=kind))

    assert paid(month, "_evt0") == Decimal("5.18")
    assert paid(month, "_evt0_hours") == 0


def test_a_rest_moved_without_the_notice_is_a_holiday_worked() -> None:
    """The hours apart and the 50%."""
    kind = HolidayWorkKind.REST_DAY
    month = run(9, HolidayWorkEvent(_DAY, hours=Decimal(8), kind=kind))

    assert paid(month, "_evt0") == Decimal("51.82")
    assert paid(month, "_evt0_hours") == Decimal("103.63")


@pytest.mark.parametrize(
    ("day", "before", "hours", "amount"),
    [
        (date(2026, 4, 14), "37.5", "3", "41.45"),
        (date(2026, 5, 12), "37.5", "3", "42.75"),
        (date(2026, 5, 12), "46", "4", "62.18"),
    ],
    ids=["to-38.5-in-april", "from-37.5-in-may", "past-48"],
)
def test_the_weekly_tiers_of_the_overtime(
    day: date, before: str, hours: str, amount: str
) -> None:
    """Art. 17 (renewal of 23 February 2026; text of 2009, p. 166), 12.9543 an hour.

    To 30 April no premium up to 38.5 hours and 10% to 48: 12.9543 x (1 + 2 x
    1.10) = 41.45.  From 1 May 10% from 37.5: 12.9543 x 3.30 = 42.75.  Past 48,
    30%: 12.9543 x (2 x 1.10 + 2 x 1.30) = 62.18.
    """
    event = OvertimeEvent(
        day, Decimal(hours), weekly_hours_before=Decimal(before)
    )

    assert paid(run(day.month, event), "_evt0") == Decimal(amount)
