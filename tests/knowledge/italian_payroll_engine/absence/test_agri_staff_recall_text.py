"""A021, signed 18 June 2024, art. 46, PDF p. 45: the recall to arms.

"gli corrisponderà per il periodo di tre mesi un'indennità mensile pari allo
stipendio in danaro".  March 2026 at level 6: the month, 1217.23, comes off
and the indemnity of L. 653/1940 comes in with the share of the two extra
months, 1217.23 x 14 / 12 = 1420.10.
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
from italian_payroll_engine.absence.insured.recall.inputs import MilitaryRecallEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    WorkerCategory,
)

pytestmark = pytest.mark.census("impiegati-tecnici-agricoli")


def test_a_month_of_recall() -> None:
    """The whole month is replaced by the indemnity the employer advances."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="impiegati-tecnici-agricoli",
                level_code="6",
                contract_type=Permanent(),
                category=WorkerCategory.IMPIEGATO,
                employment_period=EmploymentPeriod(date(2025, 9, 1)),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=(MilitaryRecallEvent(date(2026, 3, 1), date(2026, 3, 31)),)
            ),
        )
    )
    amounts = {i.item_id.rsplit("_", 1)[-1]: i.amount for i in result.pay_items}

    assert abs(amounts["abs"]) == Decimal("1217.23")
    assert amounts["inps"] == Decimal("1420.10")
