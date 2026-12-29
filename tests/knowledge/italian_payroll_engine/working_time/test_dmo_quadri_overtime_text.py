"""DMO arts. 110, 129 and 132, the overtime of the quadri (2025 text).

Art. 110 (PDF p. 38): "ai Quadri si applicano le disposizioni di cui all'art.
129".  Art. 129 (PDF p. 42): "non è dovuto alcun compenso speciale salvo per i
servizi di notte o nei giorni festivi": "la sola maggiorazione del 30%" on the
Sunday hours, the hour and 30% on the holidays, the hour and 50% at night.  The
other levels keep art. 132: 15% on weekdays, 30% on a Sunday.

Four hours, March 2026, over 168.  Quadro 2,984.22 a month: 17.7632 an hour,
71.0526 for four; Sunday 30% alone 21.32, holiday 92.37, night 106.58.  Level
IV 1,781.68: 42.4210 for four; weekday 48.78, Sunday 55.15.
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

pytestmark = pytest.mark.census("dmo-federdistribuzione")

_DAY = {
    OvertimeKind.SUNDAY: date(2026, 3, 8),
    OvertimeKind.NIGHT_SUNDAY: date(2026, 3, 8),
}


def _run(level: str, event: OvertimeEvent) -> list[Decimal]:
    quadro = level == "Q"
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="dmo-federdistribuzione",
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
        ("Q", OvertimeKind.WEEKDAY, "0.00"),
        ("Q", OvertimeKind.SUNDAY, "21.32"),
        ("Q", OvertimeKind.HOLIDAY, "92.37"),
        ("Q", OvertimeKind.NIGHT, "106.58"),
        ("IV", OvertimeKind.WEEKDAY, "48.78"),
        ("IV", OvertimeKind.SUNDAY, "55.15"),
    ],
    ids=[
        "quadro-weekday",
        "quadro-sunday",
        "quadro-holiday",
        "quadro-night",
        "level-four-weekday",
        "level-four-sunday",
    ],
)
def test_four_overtime_hours(level: str, kind: OvertimeKind, paid: str) -> None:
    """The quadro has the premium alone on a Sunday and nothing on a weekday."""
    assert _paid(level, kind) == [Decimal(paid)]
