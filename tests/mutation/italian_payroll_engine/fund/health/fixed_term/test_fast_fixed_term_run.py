"""A Turismo fixed term on FAST by request, end to end.

Art. 163 c. 3 (ipotesi 5 luglio 2024, p. 47): a level 4 on a fixed term from
1 June to 30 September 2026 asked to join.  The run of the end withholds
the worker's 2.00 and the whole 12.00 (employer 10.00 + worker 2.00) of
October, November and December: 2.00 + 3 x 12.00 = 38.00.  The employer
pays its 10.00 and the 1.00 of solidarity as in any month.  The run of the end
says, without blocking, that the months are those of the calendar year; a firm
that does not name FAST has none of it.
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
    PeriodResult,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2026, 6, 1)
_END = date(2026, 9, 30)


def _run(
    month: int,
    funds: frozenset[str] | None = frozenset({"fast", "ebnt"}),
    end: date = _END,
) -> PeriodResult:
    ended = end if month == end.month else None
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="turismo-federalberghi",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=FixedTerm(renewals=0, term_ends_on=_END),
                employment_period=EmploymentPeriod(
                    _HIRED,
                    ended,
                    TerminationCause.MUTUAL_AGREEMENT if ended else None,
                ),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                fund_opt_ins=frozenset({"fast"}),
            ),
            employer=EmployerProfile(headcount=Headcount(20), contractual_funds=funds),
            facts=PeriodFacts(),
        )
    )


def _fast(month: int, end: date = _END) -> dict[str, Decimal]:
    return {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in _run(month, end=end).pay_items
        if i.item_id.startswith("fast_")
    }


@pytest.mark.parametrize(
    ("month", "worker"),
    [(8, Decimal("2.00")), (9, Decimal("38.00"))],
    ids=["before-end", "end"],
)
def test_the_end_withholds_the_months_left(month: int, worker: Decimal) -> None:
    """Only the run of the end adds the three months left, both shares."""
    paid = _fast(month)
    assert paid == {
        "er": Decimal("10.00"),
        "solidarity": Decimal("1.00"),
        "emp": worker,
    }


@pytest.mark.parametrize(
    ("month", "funds", "said"),
    [
        (9, frozenset({"fast", "ebnt"}), [False]),
        (8, frozenset({"fast", "ebnt"}), []),
        (9, frozenset({"ebnt"}), []),
        (9, None, []),
    ],
    ids=["end", "before-end", "fast-not-paid", "funds-unstated"],
)
def test_the_year_of_the_months_left_is_a_notice(
    month: int, funds: frozenset[str] | None, said: list[bool]
) -> None:
    """The notice comes with the amount withheld, and does not block."""
    issues = _run(month, funds).issues
    assert [
        i.blocks for i in issues if i.code == "fund_idle_months_calendar_year"
    ] == said


def test_the_fee_of_the_enrolment_is_not_repeated_on_the_worker() -> None:
    """Hired on 1 June, ended on 30 June: 2.00 and 6 x 12.00 for the worker.

    The 15.00 of the enrolment are the firm's, once: 25.00 and 2.50.
    """
    assert _fast(6, date(2026, 6, 30)) == {
        "er": Decimal("25.00"),
        "solidarity": Decimal("2.50"),
        "emp": Decimal("74.00"),
    }
