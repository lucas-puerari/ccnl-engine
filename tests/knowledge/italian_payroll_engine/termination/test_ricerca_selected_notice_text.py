"""Research notice: 2002 art. 25 p. 86, 2024 arts. 124, 141 pp. 148, 166.

The 2025-2027 art. 13 c. 2 p. 9 counts only increases accrued on exit.
Level VI in March 2026 has EUR 2,170.13 monthly tabellare (table C3 p. 27).
Two months of notice include two twelfths of the thirteenth: EUR 4,701.95.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    Permanent,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("enti-ricerca-aran")

_END = date(2026, 3, 31)


def _run(
    cause: TerminationCause,
    *,
    probation: bool = False,
    fixed: bool = False,
    forfeited: bool = False,
) -> PeriodResult:
    start = date(2026, 1, 1)
    return commercio_run(
        *(() if fixed else (NoticeIndemnityEvent(_END),)),
        ccnl_id="enti-ricerca-aran",
        level_code="VI",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(
            start,
            _END,
            ended_by=cause,
            just_cause=forfeited if cause is TerminationCause.DISMISSAL else None,
            probation_until=date(2026, 4, 1) if probation else None,
        ),
        contract_type=FixedTerm(term_ends_on=_END) if fixed else Permanent(),
    )


def _notice(result: PeriodResult) -> list[Decimal | None]:
    return [d.amount for d in result.decisions if d.capability == "termination_notice"]


def test_death_and_medical_discharge_notice_at_current_rate() -> None:
    """2002 arts. 17 c. 5, 24 c. 3: 2 x (2170.13 + 2170.13/12)."""
    for cause in (TerminationCause.DEATH, TerminationCause.DISMISSAL):
        assert Decimal("4701.95") in _notice(_run(cause))


def test_failure_to_return_forfeits_employer_notice() -> None:
    """2002 art. 15 c. 3 (2017 collection p. 71): no pay on failure to return."""
    assert not any(
        d.amount
        for d in _run(TerminationCause.DISMISSAL, forfeited=True).decisions
        if d.capability == "termination_notice"
    )


def test_fixed_term_exit_in_first_half_of_probation_owes_no_notice() -> None:
    """2024 Art. 142(2), p. 171: the waiver applies at any point in probation."""
    first, end = date(2026, 3, 1), date(2026, 3, 4)
    result = commercio_run(
        NoticeIndemnityEvent(end),
        ccnl_id="enti-ricerca-aran",
        level_code="VI",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(
            first,
            end,
            ended_by=TerminationCause.DISMISSAL,
            just_cause=False,
            probation_until=date(2026, 3, 14),
        ),
        contract_type=FixedTerm(term_ends_on=date(2026, 4, 14)),
    )
    waived = next(
        d for d in result.decisions if d.reason_code == "notice_not_owed_in_probation"
    )
    assert waived.amount == Decimal("0.00")
    assert not any(_notice(result))


def test_trial_exit_and_expiry_owe_no_notice() -> None:
    """2024 arts. 124 c. 6 and 141 c. 11: zero on trial exit or term expiry."""
    for result in (
        _run(TerminationCause.DISMISSAL, probation=True),
        _run(TerminationCause.DISMISSAL, fixed=True),
    ):
        assert not any(
            d.amount for d in result.decisions if d.capability == "termination_notice"
        )
