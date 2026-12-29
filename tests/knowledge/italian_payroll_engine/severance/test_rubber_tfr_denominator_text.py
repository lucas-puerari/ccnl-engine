"""Signed base Art. 57, PDF p. 87: annual TFR pay divided by 13.5.

"La quota annua ottenuta dividendo per 13.5 i surriportati elementi retributivi
corrisposti nell'anno al lavoratore, sarà computata nella misura di 30/30."
For level I in September 2026, the monthly 1,614.73 minimum plus the
30.00 result substitute makes 1,644.73. Divide by 13.5: 121.83; the statutory
0.5% on the rounded pensionable 1,645 is 8.23. The TFR quota is 113.60.
"""

from datetime import date
from decimal import Decimal
from functools import partial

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
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    TfrFundBalance,
)
from italian_payroll_engine.period.results import PeriodResult
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as _run

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
run = partial(
    _run,
    9,
    ccnl="gomma-plastica-federazione-gomma-plastica",
    hired=date(2026, 1, 1),
    level="I",
    company_premium=False,
)


def test_thirty_thirtieths_of_the_month_over_thirteen_point_five() -> None:
    """The signed divisor is 13.5, not twelve or thirteen."""
    result = run()
    assert paid(result, "tfr_2026-09-regular") == Decimal("113.60")


def test_earlier_service_is_in_the_fund_stated_by_the_caller() -> None:
    """The signed Art. 57 note, PDF p. 88, preserves the pre-1982 reserve.

    This reserve is not inferable from a 2026 pay table. HR supplies EUR 60,000
    carried to the end of 2025; the TFR engine must use the whole stated fund.
    """
    hired = date(1979, 1, 1)

    def ending(fund: TfrFundBalance | None) -> PeriodResult:
        return PayrollEngine.bundled().calculate_period(
            PeriodInput(
                run=PayrollRun.regular(2026, 1),
                payment_date=date(2026, 1, 27),
                employment=Employment(
                    ccnl_id="gomma-plastica-federazione-gomma-plastica",
                    level_code="I",
                    contract_type=Permanent(),
                    employment_period=EmploymentPeriod(
                        hired, date(2026, 1, 31), TerminationCause.RESIGNATION
                    ),
                    seniority=SeniorityFact.since(
                        hired, SenioritySource.EMPLOYER_RECORDS
                    ),
                    pension_fund=NoPensionFund(),
                    tfr_treasury_fund=False,
                    tfr_fund=fund,
                ),
                employer=EmployerProfile(headcount=Headcount(20)),
                facts=PeriodFacts(),
            )
        )

    unknown = ending(None)
    assert "tfr_fund_unknown" in {issue.code for issue in unknown.issues}
    stated = ending(
        TfrFundBalance(
            2025, Decimal(60000), revaluations=Decimal(0), advances=Decimal(0)
        )
    )
    assert "tfr_fund_unknown" not in {issue.code for issue in stated.issues}
    (decision,) = (d for d in stated.decisions if d.capability == "tfr_revaluation")
    assert decision.inputs["fund"] == Decimal(60000)
    # January 2026: 0.363024% of the caller's carried reserve, EUR 217.81.
    assert decision.amount == Decimal("217.81")
