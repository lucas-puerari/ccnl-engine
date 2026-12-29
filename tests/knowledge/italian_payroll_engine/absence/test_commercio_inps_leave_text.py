"""Commercio Confcommercio arts. 201 and 180: paternity, L. 104 permits.

Art. 201 of the 2026 text (PDF p. 214): the CCNL adds no day to the ten
working days of art. 27-bis D.Lgs. 151/2001, paid by INPS at 100% and
advanced by the employer; the father on the leave of art. 28 has "le
stesse disposizioni di legge e di contratto previste per il congedo di
maternità" (a maternity event).  Level 4, ten working days from 2 March
2026: 10 x 1,781.68 / 26 = 685.26 off the pay (art. 214), 10 x 1,781.68
x 14 / 12 / 30 = 692.88 of indemnity (the 13th and 14th in the daily pay
of INPS).
"""

from __future__ import annotations

from datetime import date, timedelta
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
from italian_payroll_engine.events import DisabilityPermitEvent, PaternityLeaveEvent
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
_DAYS = tuple(
    d
    for d in (date(2026, 3, 2) + timedelta(days=i) for i in range(12))
    if d.weekday() < 5
)


def _decision(
    event: PaternityLeaveEvent | DisabilityPermitEvent,
) -> CalculationDecision:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="commercio-confcommercio",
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
    (decision,) = [
        d
        for d in result.decisions
        if d.capability in {"paternity_leave", "disability_permits"}
    ]
    return decision


@pytest.mark.census("commercio-confcommercio")
def test_the_ten_days_paid_by_inps() -> None:
    """No employer day; the INPS indemnity advanced in the pay."""
    decision = _decision(PaternityLeaveEvent(_DAYS))

    assert len(_DAYS) == 10
    assert (
        decision.inputs["deduction"],
        decision.inputs["indemnity"],
        decision.inputs["integration"],
    ) == (Decimal("685.26"), Decimal("692.88"), Decimal(0))


@pytest.mark.census("commercio-confcommercio")
def test_the_permits_of_art_180() -> None:
    """Three days of L. 104/1992 art. 33 c. 3 (art. 180 c), PDF p. 199.

    INPS pays the whole pay of the day, 3 x 1,781.68 / 26 = 205.58, which
    the employer advances (art. 43 D.Lgs. 151/2001).
    """
    decision = _decision(DisabilityPermitEvent(_DAYS[:3]))

    assert (
        decision.inputs["deduction"],
        decision.inputs["indemnity"],
        decision.inputs["integration"],
    ) == (Decimal("205.58"), Decimal("205.58"), Decimal(0))
