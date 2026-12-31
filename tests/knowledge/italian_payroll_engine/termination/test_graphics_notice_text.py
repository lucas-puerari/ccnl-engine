"""Graphics notice dates and ordinary missing-hour indemnity from the text."""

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
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    DismissalGround,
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

_ID = "grafica-editoria-aieg"
pytestmark = pytest.mark.census("grafica-editoria-aieg")
_HIRED = date(2025, 9, 1)


@pytest.mark.parametrize(
    ("ground", "missing", "amount"),
    [(None, 70, "782.37"), (DismissalGround.CLOSURE, 150, "1676.51")],
    ids=["ordinary", "closure"],
)
def test_notice_starts_with_the_worker_week(
    ground: DismissalGround | None, missing: int, amount: str
) -> None:
    """Tuesday to Friday at ten hours: Tuesday was worked; gaps are unpaid."""
    act, first = date(2026, 3, 6), date(2026, 3, 10)
    pattern = WorkPattern(weekday_hours=tuple(map(Decimal, (0, 10, 10, 10, 10, 0, 0))))
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 28),
            employment=Employment(
                ccnl_id=_ID,
                level_code="C2",
                contract_type=Permanent(),
                category=WorkerCategory.OPERAIO,
                full_time_week_days=5,
                work_pattern=pattern,
                employment_period=EmploymentPeriod(
                    _HIRED,
                    first,
                    TerminationCause.DISMISSAL,
                    False,
                    dismissal_ground=ground,
                ),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(act),)),
        )
    )
    due = decision(result, "notice_indemnity_due")
    assert due.inputs["notice_first_day"] == first.isoformat()
    assert due.inputs["unworked_hours"] == missing
    # 1784.84 * 13/12 * missing / 173.
    assert due.amount == Decimal(amount)


def test_clerical_start() -> None:
    """Group B up to five years: one and a half months from the 15th."""
    result = terminate(
        Leaver(_ID, "B2", _HIRED, WorkerCategory.IMPIEGATO), date(2026, 3, 10)
    )
    due = decision(result, "notice_indemnity_due")
    assert due.inputs["notice_first_day"] == "2026-03-15"
    assert due.amount == Decimal("3568.58")  # 2196.05 * 13/12 * 1.5


def test_apprenticeship_end_notice() -> None:
    """Art. 26's notice opens at the end of apprenticeship."""
    end = date(2026, 3, 10)
    worker = Leaver(
        _ID, "C2", date(2023, 4, 1), WorkerCategory.OPERAIO, apprentice_until(end)
    )
    due = decision(terminate(worker, end), "notice_indemnity_due")
    assert due.inputs["notice_last_day"] == "2026-03-25"
    assert due.inputs["indemnity_months"] == Decimal("0.5")
