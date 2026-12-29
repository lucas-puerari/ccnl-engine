"""2024 signed agreement, arts. 105(4) pp. 125-126 and 142(4) p. 169.

Each 15 contracted days gives a notice day, at most 30; resignation
halves it with a rounded-up fraction. Three blocks give three days on
employer termination and two days on resignation. A contract exceeding
450 days stays at 30 and 15 days respectively.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    Employment,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER


@pytest.mark.parametrize(
    ("agreement", "level", "cause", "days", "expected"),
    [
        ("universita-aran", "COLLABORATORE", TerminationCause.DISMISSAL, 3, "229.47"),
        ("enti-ricerca-aran", "VI", TerminationCause.DISMISSAL, 3, "235.10"),
        ("universita-aran", "COLLABORATORE", TerminationCause.RESIGNATION, 2, "152.98"),
        ("enti-ricerca-aran", "VI", TerminationCause.RESIGNATION, 2, "156.73"),
    ],
)
def test_contract_notice(
    agreement: str,
    level: str,
    cause: TerminationCause,
    days: int,
    expected: str,
) -> None:
    """2024 arts. 105(4) pp. 125-126, 142(4) p. 169: 45/15 = 3 days.

    University: (1949.99 + 182.26 + 1949.99/12) * 3/30 = EUR 229.47.
    Research: (2170.13 + 2170.13/12) * 3/30 = EUR 235.10.
    Resignation pays two thirtieths: EUR 152.98 or EUR 156.73 owed
    by the worker. Base and allowance use the 2026 salary tables pp. 7, 9.
    """
    first, end, term = date(2026, 2, 1), date(2026, 3, 10), date(2026, 3, 17)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=agreement,
                level_code=level,
                category=WorkerCategory.IMPIEGATO,
                contract_type=FixedTerm(term_ends_on=term),
                employment_period=EmploymentPeriod(first, end, cause, False),
                seniority=SeniorityFact.since(first, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(
                events=(
                    NoticeIndemnityEvent(
                        end, withheld_from_worker=cause is TerminationCause.RESIGNATION
                    ),
                )
            ),
        )
    )
    reason = (
        "notice_indemnity_due"
        if cause is TerminationCause.DISMISSAL
        else "notice_withheld_from_worker"
    )
    due = next(d for d in result.decisions if d.reason_code == reason)
    if cause is TerminationCause.DISMISSAL:
        assert due.inputs["notice_days"] == str(days)
    else:
        assert due.inputs["unworked_days"] == str(days)
    assert due.amount == Decimal(expected)
    assert due.source is not None
    assert due.source.section in {"Art. 105 c. 4", "Art. 142 c. 4"}
