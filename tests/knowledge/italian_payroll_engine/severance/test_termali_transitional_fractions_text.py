"""Aziende termali art. 43, norma transitoria: the TFR fractions until 1987.

For the "personale inquadrato nelle qualifiche di intermedi ed operai" the TFR
was 25/30 until 1983, 26/30 in 1984, 27/30 in 1985, 28/30 in 1986 and whole
from 1987.  Those years are in the fund at 31 December the caller states: a
run accrues the quota of its own month alone.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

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
    EarnedIncrements,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    TfrFundBalance,
    WorkerCategory,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("aziende-termali-federterme")


def _leave(fund: TfrFundBalance | None) -> PeriodResult:
    hired, last = date(1979, 3, 1), date(2026, 1, 31)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 1),
            payment_date=date(2026, 1, 28),
            employment=Employment(
                ccnl_id="aziende-termali-federterme",
                level_code="5",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    hired, last, TerminationCause.RESIGNATION, False
                ),
                seniority=SeniorityFact(
                    562,
                    date(2026, 1, 1),
                    SenioritySource.PAYSLIP,
                    earned=EarnedIncrements(6, Decimal("68.16")),
                ),
                roles=frozenset(),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                tfr_fund=fund,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(),
        )
    )


def test_the_fund_of_the_old_years_is_asked_and_not_accrued() -> None:
    """Without the fund the run is incomplete, whatever the quota of January."""
    result = _leave(None)

    assert "tfr_fund_unknown" in {i.code for i in result.issues}
    (found,) = (d for d in result.decisions if d.capability == "tfr_revaluation")
    assert (found.reason_code, found.amount) == ("required_fact_missing", None)


def test_the_stated_fund_is_revalued_as_it_is() -> None:
    """60,000.00 at 31 December 2025, the fractions already in it.

    One month at the rate of January 2026, 0.363024%, on the whole fund: 217.81.
    """
    fund = TfrFundBalance(
        2025,
        Decimal("60000.00"),
        revaluations=Decimal("9000.00"),
        advances=Decimal(0),
    )
    result = _leave(fund)
    assert "tfr_fund_unknown" not in {i.code for i in result.issues}
    (found,) = (d for d in result.decisions if d.capability == "tfr_revaluation")

    assert found.reason_code == "revalued"
    assert found.inputs["fund"] == Decimal("60000.00")
    assert found.amount == Decimal("217.81")
