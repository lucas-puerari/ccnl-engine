"""Fiavet signed 2019, arts. 116, 145-146 and 166-168 (pp. 48, 56, 65)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import AbsenceEvent, OvertimeEvent, WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from italian_payroll_engine.working_time.event_kinds import OvertimeKind
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision

pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")


def _decisions(
    event: AbsenceEvent | OvertimeEvent | WorkInjuryEvent,
) -> tuple[CalculationDecision, ...]:
    hired = date(2025, 1, 1)
    hours = WeeklyHours(Decimal(40))
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="agenzie-viaggio-fiavet",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                weekly_hours=hours,
                full_time_weekly_hours=hours,
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(events=(event,)),
        )
    )
    return tuple(result.decisions)


@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        (OvertimeKind.WEEKDAY, "24.80"),
        (OvertimeKind.HOLIDAY, "26.71"),
        (OvertimeKind.NIGHT, "28.62"),
    ],
)
def test_overtime_bands(kind: OvertimeKind, amount: str) -> None:
    """Two hours at 1640.69 / 172 times 130, 140 or 150 percent."""
    (band,) = [
        d
        for d in _decisions(OvertimeEvent(date(2026, 3, 10), Decimal(2), kind=kind))
        if d.reason_code == "ccnl_overtime_band_applied"
    ]
    assert band.amount == Decimal(amount)


@pytest.mark.parametrize(
    ("end_day", "waiting", "indemnity"),
    [
        (9, "0.00", "0.00"),
        (10, "37.86", "0.00"),
        (12, "113.59", "0.00"),
        (13, "113.59", "44.51"),
    ],
)
def test_employer_waiting_pay_and_insurer_advance(
    end_day: int, waiting: str, indemnity: str
) -> None:
    """9 March fully paid; 10-12 at 60% of 1640.69/26.

    On 13 March INAIL alone: 1640.69 / 172 x 40 / 6 x 14 / 12 x 60%.
    """
    (decision,) = [
        d
        for d in _decisions(WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, end_day)))
        if d.capability == "workplace_injury"
    ]
    assert decision.inputs["carenza"] == Decimal(waiting)
    assert decision.inputs["integration"] == Decimal("0.00")
    assert decision.inputs["indemnity"] == Decimal(indemnity)
    if end_day == 13:
        assert decision.inputs["indemnity_advanced"] == "yes"
        assert "indemnity_paid_by_insurer" not in decision.inputs


def test_hourly_deduction() -> None:
    """Art. 146: 1640.69 / 172 = 9.54 for an ordinary hour."""
    result = regular_period(
        ccnl_id="agenzie-viaggio-fiavet",
        level_code="4",
        year=2026,
        month=3,
        events=(AbsenceEvent(date(2026, 3, 10), Decimal(1)),),
    )
    assert result.unpaid_absence_deduction == Decimal("9.54")
