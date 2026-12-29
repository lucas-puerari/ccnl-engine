"""Signed coordinated art. 51(4), PDF p. 129, CNEL 221747.

For an employee who already followed ACRI on 1 November 1999, the
thirteenth includes the December-to-November average of percentage pay
and 40% of flat monthly mission allowances. A EUR 100 monthly mean and
EUR 50 flat mission rate add EUR 100 + EUR 20 to EUR 2,742.34 at 3A1.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent
from italian_payroll_engine.variable_pay.commission.inputs import CommissionFacts
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

pytestmark = pytest.mark.census("bancari-abi")


def _run(role: bool) -> Decimal:
    result = ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.thirteenth(2026, 12),
            payment_date=date(2026, 12, 20),
            employment=Employment(
                ccnl_id="bancari-abi",
                level_code="3A1",
                contract_type=Permanent(),
                roles=frozenset({"acri_1999"}) if role else frozenset(),
                employment_period=EmploymentPeriod(date(1998, 1, 1)),
                pension_fund=NoPensionFund(),
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(
                commission=CommissionFacts(
                    twelve_month_average=Decimal(100),
                    flat_mission_monthly=Decimal(50),
                )
                if role
                else None
            ),
        )
    )
    return result.period_gross


def test_legacy_percentage_and_flat_mission_join_only_eligible_thirteenth() -> None:
    """EUR 2,742.34 + EUR 100 + EUR 50 x 40% = EUR 2,862.34."""
    assert _run(True) == Decimal("2862.34")
    assert _run(False) == Decimal("2742.34")
