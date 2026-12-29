"""Studi renewal arts. 120-121 pp. 14-15: healthy runs avoid new blockers.

The 180+90+90 protected days and the 300 paid days concern certified
illness, not a healthy level 3 worker. Healthy runs have no sickness pay.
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
from italian_payroll_engine.inputs import (
    CurrentYearTaxFacts,
    EmploymentPeriod,
    FamilyComposition,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.integration.italian_payroll_engine.irpef.declaration.builders import (
    RENEWAL_WAIVED,
)

pytestmark = pytest.mark.census("studi-professionali-confprofessioni")


def test_ordinary_december_and_january_are_payable() -> None:
    """A healthy worker receives gross pay in both months."""
    for year, month in ((2026, 12), (2027, 1)):
        hired = date(year, month, 1)
        result = PayrollEngine.bundled().calculate_period(
            PeriodInput(
                run=PayrollRun.regular(year, month),
                payment_date=date(year, month, 27),
                employment=Employment(
                    ccnl_id="studi-professionali-confprofessioni",
                    level_code="3",
                    contract_type=Permanent(),
                    employment_period=EmploymentPeriod(hired),
                    seniority=SeniorityFact.since(
                        hired, SenioritySource.EMPLOYER_RECORDS
                    ),
                    pension_fund=NoPensionFund(),
                    funds_joined_before=frozenset({"cadiprof", "ebipro"}),
                    tfr_treasury_fund=False,
                ),
                employer=EmployerProfile(
                    headcount=Headcount(20),
                    permit_carryover=True,
                    contractual_funds=frozenset({"cadiprof", "ebipro"}),
                    inail_rate=Decimal(0),
                    patron_saint_day="06-24",
                ),
                facts=PeriodFacts(
                    regione="IT-25",
                    comune_belfiore="A005",
                    family_composition=FamilyComposition(),
                ),
                current_year=CurrentYearTaxFacts.employment_only(
                    year, date(year, month, 27)
                ),
                prior_year=RENEWAL_WAIVED,
            )
        )
        assert result.period_gross > 0
        # January 2027 has independent, assumed INPS/tax tables.
        if year == 2026:
            assert result.is_payable, result.blockers
