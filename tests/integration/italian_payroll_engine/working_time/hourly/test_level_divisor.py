"""Art. 117, cached signed renewal PDF p. 72: A 195/208, B 173.

One A1 weekday overtime hour in March 2026: monthly EUR 1,240.42 / 195
x 1.15 = EUR 7.32, rather than EUR 8.25 using the old 173 divisor.
"""

from datetime import date
from decimal import Decimal

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.pay_item.facade import OvertimeEarning

_DAY = date(2026, 3, 10)
_AGREEMENT = "portieri-fabbricati-confedilizia"


def test_a1_overtime_hour_uses_level_divisor() -> None:
    """A1: one weekday hour x 115% x 1240.42/195 = EUR 7.32."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=_AGREEMENT,
                level_code="A1",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2026, 1, 1)),
                seniority=SeniorityFact(0, date(2026, 1, 1), SenioritySource.PAYSLIP),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(1)),
            facts=PeriodFacts(
                events=(OvertimeEvent(_DAY, Decimal(1), kind=OvertimeKind.WEEKDAY),)
            ),
        )
    )
    assert sum(
        (item.amount for item in result.pay_items if isinstance(item, OvertimeEarning)),
        Decimal(0),
    ) == Decimal("7.32")
