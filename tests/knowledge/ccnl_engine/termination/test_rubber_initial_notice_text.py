"""An apprentice resigns with the notice of the initial level, Art. 2 A."""

from __future__ import annotations

from datetime import date

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.employment.period.inputs import TerminationCause
from ccnl_engine.events import NoticeIndemnityEvent
from ccnl_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)


@pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
@pytest.mark.parametrize(("initial", "days"), [("I", "14"), (None, "21")])
def test_resignation_uses_starting_i_even_after_h_progression(
    initial: str | None, days: str
) -> None:
    """Initial I owes two weeks, though paid at H; unstated, three as at H."""
    hired = date(2025, 1, 1)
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
