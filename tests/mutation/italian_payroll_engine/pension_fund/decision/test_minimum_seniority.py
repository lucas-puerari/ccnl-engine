"""A contractual-minimum fund base with the seniority increments.

``EmployerFund.minimum_seniority`` adds the increments of the run to the
minimum (Pelli art. 105, Previmoda on the ERN); without it the minimum stays
alone, whatever the increments (Laterizi art. 55, ARCO).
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
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.pension_fund.inputs import PensionFundEnrolment

_HIRED = date(2016, 1, 1)


def _employer_share(ccnl: str, level: str, fund: str) -> tuple[Decimal, Decimal]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=PensionFundEnrolment(
                    fund_code=fund, employee_rate=Decimal("0.015"), tfr_to_fund=True
                ),
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(),
        )
    )
    seniority = sum(
        (i.amount for i in result.pay_items if i.item_id.startswith("seniority_")),
        Decimal(0),
    )
    (employer,) = (
        e.amount
        for e in result.ledger_entries
        if e.entry_id.startswith("pension_fund_employer")
    )
    return seniority, employer


@pytest.mark.parametrize(
    ("ccnl", "level", "fund", "expected"),
    [
        (
            "pelli-cuoio-industria-assopellettieri",
            "4",
            "PREVIMODA",
            (Decimal("33.56"), Decimal("50.85")),
        ),
    ],
    ids=["pelli-with-increments"],
)
def test_the_increments_enter_the_base(
    ccnl: str, level: str, fund: str, expected: tuple[Decimal, Decimal]
) -> None:
    """(2000.26 + 33.56) x 2.50% = 50.85."""
    assert _employer_share(ccnl, level, fund) == expected


def test_without_the_flag_the_minimum_stays_alone() -> None:
    """Laterizi level C: increments paid, ARCO on the minimum and allowances."""
    seniority, employer = _employer_share("laterizi-industria-f021", "C", "ARCO")
    assert seniority > 0
    assert employer == Decimal("36.22")
