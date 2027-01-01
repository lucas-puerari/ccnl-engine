"""The 13th of a compulsory maternity leave at the share of the CCNL.

ANASTE art. 45 c. 23 (2025 text, PDF p. 43): "la 13° mensilità limitatamente
all'aliquota corrispondente al 20% della retribuzione".  2026, a leave from 1
March to 31 July: 7 months accrue without it, 5 only with it.  The rateo is
7 + 5 x 0.20 = 8 months of 12: scale 8/12, fraction 0.6667 of a month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.absence.insured.inputs import MaternityLeaveEvent
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent
from italian_payroll_engine.period.facts.inputs import PeriodFacts
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

_LEAVE = MaternityLeaveEvent(date(2026, 3, 1), date(2026, 7, 31))


def _thirteenth_at_termination(events: tuple[MaternityLeaveEvent, ...]) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 7),
            payment_date=date(2026, 7, 28),
            employment=Employment(
                ccnl_id="istituzioni-servizi-socio-assistenziali-anaste",
                level_code="4",
                seniority=new_hire(),
                employment_period=EmploymentPeriod(date(2025, 1, 1), date(2026, 7, 31)),
                contract_type=Permanent(),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(50)),
            facts=PeriodFacts(events=events),
        )
    )
    (quantity,) = (
        i.quantity for i in result.pay_items if i.kind == "extra_month_earning"
    )
    return quantity


def test_the_termination_liquidates_the_leave_months_at_the_share() -> None:
    """ANASTE, ending 31 July 2026: 7/12 without the leave.

    With a leave from March, 2 months + 5 x 0.20 = 3 of 12.
    """
    assert _thirteenth_at_termination(()) == Decimal(7) / Decimal(12)
    assert _thirteenth_at_termination((_LEAVE,)) == Decimal(3) / Decimal(12)
