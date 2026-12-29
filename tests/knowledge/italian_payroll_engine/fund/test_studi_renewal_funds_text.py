"""Studi renewal art. 13 pp. 3-5: the new bilateral contributions.

From January 2027 employer pays 21 CADIPROF + 10 EBIPRO = 31 per month;
worker pays 2 EBIPRO. Before then
employer pays 20 + 7 = 27. An employer outside owes 43 before and 63
from January, each month and in the two extra months, with the whole
amount included in the TFR base and not scaled for part time.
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
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.ledger.models import AccountKind

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("studi-professionali-confprofessioni")


def _run(year: int, month: int, *, inside: bool) -> PeriodResult:
    hired = date(2020, 1, 1)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(
                ccnl_id="studi-professionali-confprofessioni",
                level_code="3",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(
                headcount=Headcount(5),
                contractual_funds=frozenset({"cadiprof", "ebipro"})
                if inside
                else frozenset(),
            ),
            facts=PeriodFacts(),
        )
    )


@pytest.mark.parametrize(
    ("year", "month", "employer", "alternative"),
    [(2026, 12, "27", "43"), (2027, 1, "31", "63")],
)
def test_contributions_and_in_pay_alternative(
    year: int, month: int, employer: str, alternative: str
) -> None:
    """The employer's split and the 14-month alternative from the scan."""
    inside = _run(year, month, inside=True)
    outside = _run(year, month, inside=False)
    employer_paid = sum(
        (
            entry.amount
            for entry in inside.ledger_entries
            if entry.account is AccountKind.BILATERAL_FUND_EMPLOYER
        ),
        Decimal(0),
    )
    assert employer_paid == Decimal(employer)
    assert outside.period_gross - inside.period_gross == Decimal(alternative)
    (in_tfr,) = (d for d in inside.decisions if d.capability == "tfr")
    (out_tfr,) = (d for d in outside.decisions if d.capability == "tfr")
    assert Decimal(str(out_tfr.inputs["base"])) - Decimal(
        str(in_tfr.inputs["base"])
    ) == Decimal(alternative)
