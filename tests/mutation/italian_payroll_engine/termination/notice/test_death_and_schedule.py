"""Death before the minimum service, and a schedule nobody stated.

Tessile SMI art. 79 counts five years of service for the eligible survivor
of a worker past probation, hired with no term; footwear art. 23 pays the
scheduled hours of the weeks of notice left.
"""

from __future__ import annotations

from datetime import date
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
from italian_payroll_engine.events import NoticeIndemnityEvent, TerminationTFREvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_ENDED = date(2026, 3, 10)
_DEATH, _DISMISSAL = TerminationCause.DEATH, TerminationCause.DISMISSAL


def _run(
    ccnl: str,
    hired: date,
    cause: TerminationCause,
    *,
    probation: date | None = None,
    survivor: bool | None = None,
) -> PeriodResult:
    events = (NoticeIndemnityEvent(_ENDED),)
    tfr = TerminationTFREvent(_ENDED, eligible_death_survivor=survivor)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 28),
            employment=Employment(
                ccnl_id=ccnl,
                level_code="3",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    hired,
                    _ENDED,
                    cause,
                    False if cause is _DISMISSAL else None,
                    probation_until=probation,
                ),
                full_time_week_days=5,
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(tfr, *events) if cause is _DEATH else events),
        )
    )


def _asked(result: PeriodResult) -> bool:
    return any(
        issue.code == "death_survivor_eligibility_unknown"
        and issue.capability == "termination_notice"
        for issue in result.issues
    )


@pytest.mark.parametrize(
    ("hired", "probation", "survivor", "asked"),
    [
        (date(2021, 3, 11), None, None, True),
        (date(2021, 3, 10), None, None, False),
        (date(2021, 3, 11), None, False, False),
        (date(2026, 1, 2), date(2026, 3, 10), None, False),
        (date(2026, 1, 2), date(2026, 3, 9), None, True),
    ],
    ids=["before", "anniversary", "stated", "on_trial", "past_trial"],
)
def test_a_death_before_five_years_asks_who_receives(
    hired: date,
    probation: date | None,
    survivor: bool | None,
    asked: bool,
) -> None:
    """Only a missing fact that would change the notice is asked for."""
    result = _run(
        "tessile-smi",
        hired,
        _DEATH,
        probation=probation,
        survivor=survivor,
    )
    assert _asked(result) is asked


def test_a_dismissal_before_five_years_asks_nothing() -> None:
    """The five years belong to the death of the worker alone."""
    assert not _asked(_run("tessile-smi", date(2024, 1, 1), _DISMISSAL))


def test_hours_of_the_week_not_stated_give_no_amount() -> None:
    """The handler asks for the schedule before it prices the weeks."""
    result = _run("calzaturiero-assocalzaturifici", date(2025, 9, 1), _DISMISSAL)
    assert "notice_work_pattern_unknown" in {issue.code for issue in result.issues}
    assert not [d for d in result.decisions if d.capability == "termination_notice"]
