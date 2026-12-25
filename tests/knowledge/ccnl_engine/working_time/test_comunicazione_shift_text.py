"""Area comunicazione: the hour of the third shift is over 156.

Signed text of 2018: art. 26 (p. 26) 6% "al 1° e 2° turno. Per il 3° turno la
maggiorazione è del 24%", and 24% on the hours of the second after 22; art. 25
(p. 25) "l'orario per il 3° turno è di 36 ore settimanali a parità di
retribuzione"; art. 60 (p. 52) "In caso di orario settimanale di 36 ore la
retribuzione oraria si ottiene dividendo la retribuzione mensile per 156".

Level 4, March 2026: 1,808.56 / 173 = 10.4541, / 156 = 11.5933.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine.events import OvertimeEvent, OvertimeKind, ShiftKind, ShiftWorkEvent
from ccnl_engine.inputs import EmploymentPeriod, WeeklyHours, WorkerCategory
from tests.knowledge.ccnl_engine.employment.builders import amounts, commercio_run

if TYPE_CHECKING:
    from ccnl_engine.event.types import WorkEvent

_CCNL = "comunicazione-artigianato-confartigianato"
pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")

_SINCE_2025 = EmploymentPeriod(date(2025, 1, 1), None)
_DAY = date(2026, 3, 10)


def _paid(event: WorkEvent, category: WorkerCategory, week: int = 40) -> Decimal:
    hours = WeeklyHours(Decimal(week))
    result = commercio_run(
        event,
        ccnl_id=_CCNL,
        level_code="4",
        category=category,
        employment_period=_SINCE_2025,
        weekly_hours=hours,
        full_time_weekly_hours=hours,
    )
    return sum(amounts(result, "2026-03-regular_evt0"), Decimal(0))


@pytest.mark.parametrize("category", [WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO])
@pytest.mark.parametrize(
    ("kind", "service", "hours", "paid"),
    [
        (ShiftKind.DAY, None, 8, "5.02"),
        (ShiftKind.NIGHT, None, 8, "22.26"),
        (ShiftKind.NIGHT, "secondo_turno_dopo_22", 2, "5.02"),
    ],
    ids=["first-and-second", "third", "second-after-22"],
)
def test_the_shifts(
    kind: ShiftKind,
    service: str | None,
    hours: int,
    paid: str,
    category: WorkerCategory,
) -> None:
    """8 x 10.4541 x 6%, 8 x 11.5933 x 24%, 2 x 10.4541 x 24%."""
    event = ShiftWorkEvent(
        _DAY, hours=Decimal(hours), kind=kind, service=service, regular=True
    )

    assert _paid(event, category) == Decimal(paid)


@pytest.mark.parametrize(
    ("week", "paid"), [(40, "141.13"), (36, "156.51")], ids=["173", "156"]
)
def test_every_hour_of_a_week_of_36(week: int, paid: str) -> None:
    """Ten hours at 35%: 10 x 10.4541 x 1.35 and 10 x 11.5933 x 1.35."""
    event = OvertimeEvent(_DAY, hours=Decimal(10), kind=OvertimeKind.WEEKDAY)

    assert _paid(event, WorkerCategory.OPERAIO, week) == Decimal(paid)
