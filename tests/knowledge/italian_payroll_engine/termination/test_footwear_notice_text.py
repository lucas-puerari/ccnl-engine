"""Footwear Arts. 23 and 89, 99 and 110: contractual hours and weighted service."""

from __future__ import annotations

from dataclasses import replace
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
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
    WorkPattern,
)
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    apprentice_until,
    decision,
    terminate,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_ID = "calzaturiero-assocalzaturifici"
pytestmark = pytest.mark.census("calzaturiero-assocalzaturifici")
_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_PATTERN = WorkPattern(weekday_hours=tuple(map(Decimal, (4, 10, 8, 10, 8, 0, 0))))


def _run(
    act: date,
    ended: date,
    fact: SeniorityFact,
    *,
    manual: bool = True,
    intermediate: bool = False,
    pattern: WorkPattern | None = None,
    cause: TerminationCause = _D,
) -> PeriodResult:
    hired = date(2025, 9, 1) if manual else date(2020, 3, 10)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 28),
            employment=Employment(
                ccnl_id=_ID,
                level_code="3" if manual else "6",
                contract_type=Permanent(),
                category=WorkerCategory.OPERAIO if manual else WorkerCategory.IMPIEGATO,
                employment_period=EmploymentPeriod(hired, ended, cause, False),
                seniority=fact,
                full_time_week_days=5,
                work_pattern=pattern,
                roles=frozenset({"intermedio"}) if intermediate else frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=(NoticeIndemnityEvent(act, withheld_from_worker=True),)
            ),
        )
    )


@pytest.mark.parametrize(
    ("cause", "reason"),
    [(_D, "notice_indemnity_due"), (_R, "notice_withheld_from_worker")],
    ids=["dismissal", "resignation"],
)
def test_missing_contract_hours(cause: TerminationCause, reason: str) -> None:
    """After a four-hour Monday, 76 scheduled hours remain in the two weeks."""
    fact = SeniorityFact.since(date(2025, 9, 1), SenioritySource.EMPLOYER_RECORDS)
    result = _run(
        date(2026, 3, 8), date(2026, 3, 9), fact, pattern=_PATTERN, cause=cause
    )
    due = decision(result, reason)
    assert due.inputs["unworked_hours"] == 76
    assert due.amount == Decimal("898.33")  # 1843.95 * 13/12 * 76/169


@pytest.mark.parametrize(("cause", "ended"), [(_D, 9), (_R, 9), (_D, 22), (_R, 22)])
def test_do_not_guess_hours(cause: TerminationCause, ended: int) -> None:
    """Without weekday hours no scheduled notice amount is calculated."""
    fact = SeniorityFact.since(date(2025, 9, 1), SenioritySource.EMPLOYER_RECORDS)
    result = _run(date(2026, 3, 8), date(2026, 3, ended), fact, cause=cause)
    assert "notice_work_pattern_unknown" in {issue.code for issue in result.issues}
    assert not [d for d in result.decisions if d.capability == "termination_notice"]


@pytest.mark.parametrize(
    ("intermediate", "months", "pays"),
    [(True, "60", "1"), (False, "57", "1.5")],
    ids=["intermediate", "clerk"],
)
def test_weighted_service_dismissal(intermediate: bool, months: str, pays: str) -> None:
    """Of 72 months, 20 former manual months count at 40% or 25%."""
    act = date(2026, 3, 10)
    fact = SeniorityFact(72, act, SenioritySource.EMPLOYER_RECORDS, operaio_months=20)
    result = _run(act, act, fact, manual=False, intermediate=intermediate)
    due = decision(result, "notice_indemnity_due")
    assert due.inputs["notice_first_day"] == "2026-03-15"
    assert due.inputs["months_of_service"] == months
    assert due.inputs["indemnity_months"] == Decimal(pays)


def test_unstated_former_service() -> None:
    """Unknown prior service is not the same as zero months in the former category."""
    act = date(2026, 3, 10)
    fact = SeniorityFact(72, act, SenioritySource.EMPLOYER_RECORDS)
    result = _run(act, act, fact, manual=False)
    assert "notice_former_service_unknown" in {issue.code for issue in result.issues}


def test_apprenticeship_end_notice() -> None:
    """At the training deadline the distinct 15 calendar days apply."""
    end = date(2026, 3, 10)
    contract = replace(apprentice_until(end), objective_one_area=False)
    worker = Leaver(_ID, "3", date(2023, 4, 1), WorkerCategory.OPERAIO, contract)
    due = decision(terminate(worker, end), "notice_indemnity_due")
    assert due.inputs["notice_last_day"] == "2026-03-25"
    assert due.inputs["indemnity_months"] == Decimal("0.5")
