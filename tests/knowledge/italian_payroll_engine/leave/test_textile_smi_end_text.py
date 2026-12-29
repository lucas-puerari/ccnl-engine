"""SMI arts. 92 and 45, signed 2022 PDF pp. 96-97 and 67.

The end of the employment pays the ferie left. A level 3 worker hired on
1 March 2026 and leaving on 31 March earns 20/12 days. The daily rate of
the 40-hour, five-day week is eight hours at 1,853.17 / 173: EUR 85.6957;
20/12 at that rate is EUR 142.83, without any unused ferie from another year.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)
from italian_payroll_engine.leave.types import MonthCredit
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(("days", "credited"), [(13, False), (14, True), (15, True)])
def test_two_weeks_credit_a_month_of_ferie(days: int, credited: bool) -> None:
    """Art. 92: a fraction of at least two weeks is a twelfth, not 15 days."""
    assert MonthCredit.TWO_WEEKS.credits(days, 31) is credited


@pytest.mark.parametrize("start_day", [1, 18])
def test_a_leaver_is_paid_the_ferie_of_the_month(start_day: int) -> None:
    """The four weeks can be paid out only on the end of the employment."""
    worker = Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        seniority=SeniorityFact(
            months=0,
            as_of=date(2026, 3, 1),
            source=SenioritySource.EMPLOYER_RECORDS,
            apprenticeship_months=0,
        ),
        roles=frozenset(),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
        employment_period=EmploymentPeriod(
            date(2026, 3, start_day), date(2026, 3, 31), TerminationCause.RESIGNATION
        ),
    )
    result = regular_period(employment=worker, year=2026, month=3)

    assert [
        item.amount for item in result.pay_items if item.kind == "leave_settlement_item"
    ] == [Decimal("142.83")]
