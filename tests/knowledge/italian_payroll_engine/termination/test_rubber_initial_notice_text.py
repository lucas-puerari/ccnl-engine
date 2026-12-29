"""An apprentice resigns with the notice of the initial level, Art. 2 A."""

from __future__ import annotations

from datetime import date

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
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)


@pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
@pytest.mark.parametrize(
    ("hired", "initial", "days"),
    [
        (date(2025, 1, 1), "I", "14"),
        (date(2025, 12, 31), "I", "14"),
        (date(2025, 1, 1), None, "21"),
        (date(2026, 1, 1), "I", "21"),
    ],
    ids=["2025", "last-of-2025", "unstated", "2026"],
)
def test_resignation_uses_starting_i_even_after_h_progression(
    hired: date, initial: str | None, days: str
) -> None:
    """Hired at I by 2025: two weeks, though paid at H; three from 2026."""
    ended = date(2026, 6, 30)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id="gomma-plastica-federazione-gomma-plastica",
                level_code="H",
                contract_type=Apprentice(
                    months_elapsed=17,
                    initial_level=initial,
                    levels_below=1,
                ),
                employment_period=EmploymentPeriod(
                    hired, ended, TerminationCause.RESIGNATION, False
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(ended),)),
        )
    )
    (owed,) = (
        issue for issue in result.issues if issue.code == "notice_owed_by_worker"
    )
    assert f"{days} unworked days" in owed.message
