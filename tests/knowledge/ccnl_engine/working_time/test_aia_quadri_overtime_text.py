"""AIA arts. 6 and 15, the overtime of the quadri and on Sundays.

Signed CCNL of 14 November 2023.  Art. 6 (PDF p. 7) puts the quadri at the
levels 2 and 3 of area 1.  Art. 15 (p. 21 and 22): "Il lavoro svolto dai Quadri
oltre il normale orario di lavoro non dà diritto al compenso per il lavoro
straordinario"; "I dipendenti che prestano la propria opera nei giorni festivi
[...] avranno diritto alle sole maggiorazioni [...] e al giorno di riposo
compensativo".  Lett. c) counts the Sundays as festive: 50%, 70% at night.

Four hours, March 2026, over 164.67.  Level 1/2, 2,392.51 a month: 14.5291 an
hour, 58.1165 for four; 50% alone 29.06, 70% alone 40.68.  Level 1/4,
2,183.71: 13.2611, 53.0445 for four; with 50% 79.57, with 70% 90.18.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.inputs import EmploymentPeriod
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.results import PeriodResult
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId
from ccnl_engine.working_time.inputs import OvertimeEvent, OvertimeKind

pytestmark = pytest.mark.census("organizzazioni-allevatori-aia")

_DAY = {
    OvertimeKind.SUNDAY: date(2026, 3, 8),
    OvertimeKind.NIGHT_SUNDAY: date(2026, 3, 8),
}


def _run(level: str, event: OvertimeEvent) -> list[Decimal]:
    quadro = level in {"1/2", "1/3"}
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="organizzazioni-allevatori-aia",
            level_code=level,
            category=WorkerCategory.QUADRO if quadro else WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(event,),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]


def _paid(level: str, kind: OvertimeKind) -> list[Decimal]:
    day = _DAY.get(kind, date(2026, 3, 12))
    return _run(level, OvertimeEvent(day, Decimal(4), kind=kind))


@pytest.mark.parametrize(
    ("level", "kind", "paid"),
    [
        ("1/2", OvertimeKind.WEEKDAY, "0.00"),
        ("1/2", OvertimeKind.NIGHT, "0.00"),
        ("1/2", OvertimeKind.SUNDAY, "29.06"),
        ("1/2", OvertimeKind.HOLIDAY, "29.06"),
        ("1/2", OvertimeKind.NIGHT_HOLIDAY, "40.68"),
        ("1/3", OvertimeKind.WEEKDAY, "0.00"),
        ("1/4", OvertimeKind.SUNDAY, "79.57"),
        ("1/4", OvertimeKind.NIGHT_SUNDAY, "90.18"),
    ],
    ids=[
        "quadro-weekday",
        "quadro-night",
        "quadro-sunday",
        "quadro-holiday",
        "quadro-night-holiday",
        "level-three-weekday",
        "level-four-sunday",
        "level-four-night-sunday",
    ],
)
def test_four_overtime_hours(level: str, kind: OvertimeKind, paid: str) -> None:
    """Nothing or the premium alone for a quadro, the hour with it for the others."""
    assert _paid(level, kind) == [Decimal(paid)]
