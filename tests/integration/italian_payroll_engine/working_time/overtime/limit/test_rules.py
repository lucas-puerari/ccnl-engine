"""Yearly limits of the overtime and of the elastic hours, as notices.

Edilizia ANCE art. 19 (testo coordinato 2025, p. 20): 250 overtime hours a
year, 150 of them with the worker's consent, so past the first 100; art. 78
(p. 70): elastic hours up to 30% of the normal annual part-time hours, 312
of 1040.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import OvertimeEvent, OvertimeKind
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.overtime.limit.rules import (
    OVERTIME_LIMIT_PASSED,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_DAY = date(2026, 3, 10)


def _overtime(
    before: Decimal | None, kind: OvertimeKind = OvertimeKind.WEEKDAY
) -> OvertimeEvent:
    return OvertimeEvent(
        _DAY, hours=Decimal(10), kind=kind, annual_overtime_hours_before=before
    )


def test_a_run_past_the_limit_pays_the_hours_with_a_final_notice() -> None:
    """The overtime is paid the same; the notice blocks nothing."""

    def run(before: Decimal | None) -> PeriodResult:
        return calculate_period(
            PeriodCalculationRequest(
                employer=EmployerProfile(headcount=Headcount(20)),
                period_id=PeriodId(2026, 3),
                payment_date=date(2026, 3, 27),
                ccnl_id="edilizia-ance",
                level_code="2",
                opening_state=PeriodState.zero(),
                events=(_overtime(before),),
            ),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )

    within, past = run(Decimal(0)), run(Decimal(245))
    (notice,) = (i for i in past.issues if i.code == OVERTIME_LIMIT_PASSED)
    assert not notice.blocks
    assert notice.status is CalculationStatus.FINAL
    assert "255 hours in the year" in notice.message
    assert within.period_gross == past.period_gross
    assert not any(i.code == OVERTIME_LIMIT_PASSED for i in within.issues)
