"""Telecomunicazioni art. 26, nota a verbale: the levels with no overtime pay.

Coordinated text of the CCNL of 11 November 2025, PDF p. 74: "ai lavoratori
inquadrati nei livelli 6° e 7°, dal 1° luglio 2026 appartenenti all'Area
Professionale C, fasce retributive 3 e 4 in quanto personale con funzioni
direttive e al personale Quadro inquadrato all'Area Professionale D, fascia
retributiva 1, non spetta il compenso per le prestazioni eccedenti l'orario
normale contrattuale. Restano salvi i trattamenti di miglior favore in essere."

Level C2 keeps its overtime: 2,056.60 a month over 173, 11.8879 an hour; two
hours with the 25% and two with the 30%, on 2,014.74 over 173 (art. 30 c. 11, the
sector element left out), 60.36.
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

pytestmark = pytest.mark.census("telecomunicazioni-asstel")

_DAY = {
    OvertimeKind.SUNDAY: date(2026, 3, 8),
    OvertimeKind.NIGHT_SUNDAY: date(2026, 3, 8),
}


def _run(level: str, event: OvertimeEvent) -> list[Decimal]:
    quadro = level == "D1"
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="telecomunicazioni-asstel",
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
    "kind",
    [
        OvertimeKind.WEEKDAY,
        OvertimeKind.SUNDAY,
        OvertimeKind.HOLIDAY,
        OvertimeKind.NIGHT,
        OvertimeKind.NIGHT_HOLIDAY,
        OvertimeKind.NIGHT_SUNDAY,
        OvertimeKind.HOLIDAY_COMPENSATORY_REST,
        OvertimeKind.NIGHT_HOLIDAY_COMPENSATORY_REST,
    ],
    ids=lambda kind: kind.value,
)
@pytest.mark.parametrize("level", ["C3", "C4", "D1"])
def test_no_pay_past_the_normal_hours(level: str, kind: OvertimeKind) -> None:
    """Every overtime of the three levels, whatever its kind."""
    assert _paid(level, kind) == [Decimal("0.00")]


def test_level_c2_keeps_its_overtime() -> None:
    """The highest level the note does not name."""
    assert _paid("C2", OvertimeKind.WEEKDAY) == [Decimal("60.36")]


def test_a_better_treatment_in_place_is_stated_by_the_caller() -> None:
    """C3, 2,317.44 a month: 13.3956 an hour, four hours at 1.25 are 66.98."""
    event = OvertimeEvent(date(2026, 3, 12), Decimal(4), multiplier=Decimal("1.25"))

    assert _run("C3", event) == [Decimal("66.98")]
