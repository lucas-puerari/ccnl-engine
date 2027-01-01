"""Tables A, A-bis, A-ter and A-quater, signed renewal PDF pp. 2, 4, 6, 8.

A1's full-time March 2026 monthly conglobated salary is EUR 1,240.42:
one complete monthly base of 1,240.42, with no seniority or allowances.
Before these levels were available no A1 monthly amount could be calculated.
Hourly rates and accommodation-dependent pay are deliberately not asserted.
"""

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
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
)


def test_a1_hand_computed_full_month() -> None:
    """March 2026 A1: 1 x 1240.42 monthly base = EUR 1240.42."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="portieri-fabbricati-confedilizia",
                level_code="A1",
                seniority=SeniorityFact(0, date(2026, 1, 1), SenioritySource.PAYSLIP),
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2026, 1, 1)),
            ),
            employer=EmployerProfile(headcount=Headcount(1)),
        )
    )
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if item.kind == "base_salary_earning"
        ),
        Decimal(0),
    ) == Decimal("1240.42")
