"""A Terme fixed term on FONTUR by request, end to end.

Art. 77 VI (CCNL 2024-2027, PDF p. 67): a fixed term over three months joins
on a written request at the hiring, the worker bearing "l'intero onere
relativo ai periodi dell'anno non lavorati".  Level 6, 1 June to 30
September 2026: the run of the end withholds the worker's 2.00 and the whole
12.00 (10.00 + 2.00) of October, November and December, 38.00; the employer
pays its 10.00 and 1.00 of INPS solidarity (a health fund).  A term of three
months is not enrolled.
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
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2026, 6, 1)


def _fontur(month: int, end: date = date(2026, 9, 30)) -> dict[str, Decimal]:
    ended = end if month == end.month else None
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="aziende-termali-federterme",
                level_code="6",
                contract_type=FixedTerm(renewals=0, term_ends_on=end),
                employment_period=EmploymentPeriod(
                    _HIRED,
                    ended,
                    TerminationCause.MUTUAL_AGREEMENT if ended else None,
                ),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                fund_opt_ins=frozenset({"fontur_terme"}),
            ),
            employer=EmployerProfile(
                headcount=Headcount(20),
                contractual_funds=frozenset({"fontur_terme"}),
            ),
            facts=PeriodFacts(),
        )
    )
    return {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if i.item_id.startswith("fontur_terme_")
    }


@pytest.mark.census("aziende-termali-federterme")
@pytest.mark.parametrize(
    ("month", "worker"),
    [(8, Decimal("2.00")), (9, Decimal("38.00"))],
    ids=["before-end", "end"],
)
def test_the_end_withholds_the_months_left(month: int, worker: Decimal) -> None:
    """Only the run of the end adds the three months left, both shares."""
    assert _fontur(month) == {
        "er": Decimal("10.00"),
        "solidarity": Decimal("1.00"),
        "emp": worker,
    }


@pytest.mark.census("aziende-termali-federterme")
def test_a_term_of_three_months_is_not_enrolled() -> None:
    """June to August: not over three months, no FONTUR share."""
    assert _fontur(7, end=date(2026, 8, 31)) == {}
