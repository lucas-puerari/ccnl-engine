"""Full March 2026 payroll runs for the INPS-paid parental absences."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import (
    LeaveHours,
    NursingRestEvent,
    PaternityLeaveEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision

_HIRED = date(2025, 1, 1)

#: Ten working days from Monday 2 March 2026.
TEN_DAYS = tuple(
    d
    for d in (date(2026, 3, 2) + timedelta(days=i) for i in range(12))
    if d.weekday() < 5
)
#: Two hours of daily rest from 2 to 6 March 2026, child born 1 October 2025.
NURSING = NursingRestEvent(
    tuple(LeaveHours(date(2026, 3, d), Decimal(2)) for d in (2, 3, 4, 5, 6)),
    date(2025, 10, 1),
)


def decision(
    ccnl_id: str, event: NursingRestEvent | PaternityLeaveEvent
) -> tuple[Decimal, Decimal, Decimal]:
    """Run March 2026 at level 4 with one parental event.

    Returns:
        The pay taken off, the INPS indemnity advanced and the employer
        integration of the event.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(event,)),
        )
    )
    found: list[CalculationDecision] = [
        d
        for d in result.decisions
        if d.capability in {"nursing_rests", "paternity_leave"}
    ]
    (only,) = found
    return (
        Decimal(only.inputs["deduction"]),
        Decimal(only.inputs["indemnity"]),
        Decimal(only.inputs["integration"]),
    )
