"""Signed base Art. 7 c. 3, PDF p. 29: prior operaio service counts half.

For an employee in groups 1/2, five weeks start after ten years (121
months). Of 180 months total, 120 formerly as operaio count 60: effective
service is 120 months, hence 20 days. With 118 formerly as operaio,
effective service is 121 months, hence 25 days. The scatti still use the
whole seniority (Art. 7 c. 2).
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import EmploymentPeriod, NoPensionFund, Permanent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


@pytest.mark.parametrize(
    ("operaio_months", "annual_days"),
    [(0, "25"), (118, "25"), (120, "20")],
)
def test_former_operaio_months_count_half_for_ferie(
    operaio_months: int, annual_days: str
) -> None:
    """The former category affects the five-week threshold, not scatti."""
    hired = date(2011, 1, 1)
    worker = Employment(
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
        level_code="C",
        seniority=SeniorityFact(
            180,
            date(2026, 1, 1),
            SenioritySource.EMPLOYER_RECORDS,
            operaio_months=operaio_months,
        ),
        employment_period=EmploymentPeriod(hired, None),
        roles=frozenset({"gruppi_1_2"}),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(employment=worker)
    balance = result.closing_state.accrual.leave.balance(LeaveBucket.FERIE, 2026)
    assert balance.accrued_twelfths == Decimal(annual_days)
