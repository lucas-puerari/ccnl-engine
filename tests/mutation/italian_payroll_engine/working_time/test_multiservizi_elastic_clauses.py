"""Hand oracle for the art. 33 elastic clauses of Multiservizi ANIP.

March 2026, level 2: tabellare 779.21, contingenza 513.96, EDR 10.33,
divisor 173.  Two hours moved under the clause (ex flessibile) take 10% of
the global hour alone: 2 x 10% x 1303.50 / 173 = 1.51.  Two hours added
under an elastic clause take the supplementary treatment plus 1.5%:
2 x (1303.50 + 29.5% x 1293.17) / 173 = 19.48.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import OvertimeEvent
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.event_kinds import OvertimeKind


def _overtime(kind: OvertimeKind) -> tuple[Decimal | None, object]:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="multiservizi-anip",
            level_code="2",
            weekly_hours=WeeklyHours(Decimal(20)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
            opening_state=PeriodState.zero(),
            roles=frozenset(),
            events=(OvertimeEvent(date(2026, 3, 12), Decimal(2), kind=kind),),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    decision = next(
        d
        for d in result.decisions
        if d.capability == "overtime" and d.reason_code == "ccnl_overtime_band_applied"
    )
    return decision.amount, decision.inputs["band_code"]


@pytest.mark.census("multiservizi-anip")
@pytest.mark.parametrize(
    ("kind", "amount", "band"),
    [
        (OvertimeKind.ELASTIC_PLACEMENT, "1.51", "OT_CLAUSOLA_FLESSIBILE"),
        (OvertimeKind.ELASTIC_INCREASE, "19.48", "OT_CLAUSOLA_ELASTICA"),
    ],
)
def test_elastic_clause_hours(kind: OvertimeKind, amount: str, band: str) -> None:
    """Moved hours take the 10% premium only; added ones 1 + 29.5% of base."""
    assert _overtime(kind) == (Decimal(amount), band)
