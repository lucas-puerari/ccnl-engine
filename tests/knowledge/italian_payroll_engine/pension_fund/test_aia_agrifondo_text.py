"""AIA art. 55, AGRIFONDO (signed CCNL of 14 November 2023, pp. 55-56).

"1,2% a carico del datore di lavoro commisurato alla retribuzione utile per
il calcolo del TFR nel periodo di riferimento; 1,2% a carico del lavoratore".
Level 2/3 with five years of service, March 2026: 1,895.67 and the scatti
123.15, TFR base 2,018.82; 1.2% is 24.2258, 24.23 from each side.
"""

from __future__ import annotations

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
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    PensionFundEnrolment,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.results import AccountKind

pytestmark = pytest.mark.census("organizzazioni-allevatori-aia")

_HIRED = date(2020, 1, 1)


@pytest.mark.parametrize(
    "account",
    [AccountKind.PENSION_FUND_EMPLOYER, AccountKind.PENSION_FUND_EMPLOYEE],
    ids=["employer", "employee"],
)
def test_one_point_two_percent_of_the_tfr_base(account: AccountKind) -> None:
    """24.23 a side on a TFR base of 2,018.82."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="organizzazioni-allevatori-aia",
                level_code="2/3",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=PensionFundEnrolment(
                    "AGRIFONDO", Decimal("0.012"), tfr_to_fund=False
                ),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )
    paid = [e.amount for e in result.ledger_entries if e.account == account]
    assert paid == [Decimal("24.23")]
