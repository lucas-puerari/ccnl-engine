"""Energia e petrolio arts. 27, 28 and 55, the overtime of the quadri.

Text of 2025 to 2027.  Art. 28 (PDF p. 89): for the quadri the overtime "è
assorbito nel trattamento economico globale annuo [...] Tuttavia, i compensi e
le maggiorazioni [...] sono riconosciuti [...] nel caso di lavoro prestato in
festività, in orario notturno oppure di sabato"; art. 27 (p. 88) counts the
Sundays as festive.  Art. 55 (p. 114) speaks of the "quadri non turnisti", so a
quadro on shifts keeps the weekday overtime.

Four hours, March 2026, over 174.5.  Level 1/3, 4,114.87 a month: 23.5809 an
hour, 94.3237 for four; 1.10 is 103.76, 1.55 146.20, 1.60 150.92, 1.65 155.63.
Level 2/1, 3,376.25: 77.3926 for four, 85.13 at 1.10.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind

pytestmark = pytest.mark.census("energia-petrolio-confindustria")

_DAY = {
    OvertimeKind.SUNDAY: date(2026, 3, 8),
    OvertimeKind.NIGHT_SUNDAY: date(2026, 3, 8),
}


def _run(level: str, event: OvertimeEvent) -> list[Decimal]:
    quadro = level == "1-3"
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="energia-petrolio-confindustria",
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
    ("kind", "paid"),
    [
        (OvertimeKind.WEEKDAY, "0.00"),
        (OvertimeKind.SATURDAY, "103.76"),
        (OvertimeKind.SUNDAY, "146.20"),
        (OvertimeKind.HOLIDAY, "150.92"),
        (OvertimeKind.NIGHT, "155.63"),
    ],
    ids=["weekday", "saturday", "sunday", "holiday", "night"],
)
def test_four_overtime_hours_of_a_quadro(kind: OvertimeKind, paid: str) -> None:
    """The weekday hours are in the yearly pay, the others are paid."""
    assert _paid("1-3", kind) == [Decimal(paid)]


def test_a_quadro_on_shifts_keeps_the_weekday_overtime() -> None:
    """Art. 55 takes the overtime from the "quadri non turnisti" only."""
    event = OvertimeEvent(date(2026, 3, 12), Decimal(4), in_periodic_shift=True)

    assert _run("1-3", event) == [Decimal("103.76")]


def test_level_two_keeps_the_weekday_overtime() -> None:
    """The level below the quadri: 77.3926 x 1.10."""
    assert _paid("2-1", OvertimeKind.WEEKDAY) == [Decimal("85.13")]
