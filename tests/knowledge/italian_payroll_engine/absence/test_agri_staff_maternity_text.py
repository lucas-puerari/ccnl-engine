"""A021, signed 18 June 2024, art. 40(c), PDF p. 41.

Mandatory maternity is topped up to 100% of the normal pay. For a full
February 2026 at level 6 the normal monthly wage is 1217.23 EUR. INPS pays
80% of 28 days of the monthly 1217.23 with two extra-month twelfths,
spread over 30 days: 1217.23 * (14/12) / 30 * 28 * 0.8 = 1060.34 EUR.
The employer therefore pays 1217.23 - 1060.34 = 156.89 EUR.
"""

from datetime import date
from decimal import Decimal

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
from italian_payroll_engine.absence.insured.inputs import MaternityLeaveEvent
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent

pytestmark = pytest.mark.census("impiegati-tecnici-agricoli")


def test_mandatory_maternity_top_up_reaches_full_pay() -> None:
    """The employer makes up the difference between INPS and normal gross pay."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 2),
            payment_date=date(2026, 2, 27),
            employment=Employment(
                ccnl_id="impiegati-tecnici-agricoli",
                level_code="6",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(date(2025, 9, 1)),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=(MaternityLeaveEvent(date(2026, 2, 1), date(2026, 2, 28)),)
            ),
        )
    )
    items = {i.item_id.rsplit("_", 1)[-1]: i.amount for i in result.pay_items}
    assert items["inps"] == Decimal("1060.34")
    assert items["intg"] == Decimal("156.89")
