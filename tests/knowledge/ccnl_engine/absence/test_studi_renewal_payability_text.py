"""Studi renewal arts. 120-121 pp. 14-15: unaffected runs stay payable.

The 180+90+90 protected days and the 300 paid days concern certified
illness, not a healthy level 3 worker. A worker with no sick days in
December 2026 or January 2027 must not traverse either open gap.
"""

from datetime import date

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

pytestmark = pytest.mark.census("studi-professionali-confprofessioni")


def test_ordinary_december_and_january_are_payable() -> None:
    """Neither a pre-signature sickness nor a past-270 day gap exists."""
    hired = date(2020, 1, 1)
    for year, month in ((2026, 12), (2027, 1)):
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
                    tfr_treasury_fund=False,
                ),
                employer=EmployerProfile(headcount=Headcount(20)),
                facts=PeriodFacts(),
            )
        )
        assert not any(
            item.id.endswith((
                "studi_disability_comporto_360",
                "studi_sickness_december_boundary",
            ))
            for item in result.limitations
        )
        assert result.period_gross > 0
