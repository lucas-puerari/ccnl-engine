"""Thermal establishment funds, level 6, June 2026 ordinary month.

Base 852.62 + contingenza 510.89 = 1363.51; each observatory share
is 0.10% = 1.36 after cent rounding. FONTUR annual 120/24 accrues
10 employer and 2 worker per ordinary month: total 11.36 employer and
3.36 worker (before: 0/0). No enrolment fee: hired in 2025.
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
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.results import AccountKind


def _run(funds: frozenset[str], *, fourteenth: bool = False) -> PeriodResult:
    hired = date(2025, 1, 1)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.fourteenth(2026, 6)
            if fourteenth
            else PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id="aziende-termali-federterme",
                level_code="6",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(10), contractual_funds=funds),
        )
    )


def _posted(result: PeriodResult, account: AccountKind) -> Decimal:
    return sum(
        (entry.amount for entry in result.ledger_entries if entry.account is account),
        Decimal(0),
    )


@pytest.mark.census("aziende-termali-federterme")
def test_ordinary_month_accrues_both_employer_and_worker_shares() -> None:
    """1363.51 times .001 = 1.36 each; FONTUR 120/12 = 10, 24/12 = 2."""
    result = _run(frozenset({"fontur_terme"}))
    assert _posted(result, AccountKind.BILATERAL_FUND_EMPLOYER) == Decimal("11.36")
    assert _posted(result, AccountKind.BILATERAL_FUND_EMPLOYEE) == Decimal("3.36")


def test_unpaid_health_fund_owes_the_wage_element() -> None:
    """Unpaid FONTUR owes 16 gross; the observatory still costs 1.36 each."""
    result = _run(frozenset())
    assert _posted(result, AccountKind.BILATERAL_FUND_EMPLOYER) == Decimal("1.36")
    assert _posted(result, AccountKind.BILATERAL_FUND_EMPLOYEE) == Decimal("1.36")
    assert any(
        item.item_id.startswith("allowance_fontur_terme_element_")
        and item.amount == Decimal(16)
        for item in result.pay_items
    )


@pytest.mark.census("aziende-termali-federterme")
def test_unpaid_health_fund_element_also_applies_to_fourteenth() -> None:
    """The EUR 16 wage element is owed for 14 instalments, not fund shares."""
    result = _run(frozenset(), fourteenth=True)
    paid = _run(frozenset({"fontur_terme"}), fourteenth=True)
    assert _posted(result, AccountKind.BILATERAL_FUND_EMPLOYER) == 0
    assert result.period_gross - paid.period_gross == Decimal(16)


@pytest.mark.census("aziende-termali-federterme")
@pytest.mark.parametrize(
    ("opted_in", "worker"),
    [(True, [Decimal("62.00")]), (False, [])],
    ids=["written-request", "no-request"],
)
def test_the_temporary_worker_bears_the_months_not_worked(
    opted_in: bool, worker: list[Decimal]
) -> None:
    """Art. 77 VI (p. 68): seven months of 2026, joining on written request.

    The last run takes the worker's 24 / 12 = 2 of July and the whole
    (120 + 24) / 12 = 12 of August to December: 2 + 5 x 12 = 62.
    """
    hired, ended = date(2026, 1, 1), date(2026, 7, 31)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 7),
            payment_date=date(2026, 7, 27),
            employment=Employment(
                ccnl_id="aziende-termali-federterme",
                level_code="6",
                contract_type=FixedTerm(renewals=0, term_ends_on=ended),
                employment_period=EmploymentPeriod(
                    hired, ended, TerminationCause.MUTUAL_AGREEMENT
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                fund_opt_ins=frozenset({"fontur_terme"} if opted_in else ()),
            ),
            employer=EmployerProfile(
                headcount=Headcount(10),
                contractual_funds=frozenset({"fontur_terme"}),
            ),
        )
    )

    assert [
        i.amount
        for i in result.pay_items
        if i.item_id.startswith("fontur_terme_") and i.item_id.endswith("_emp")
    ] == worker
