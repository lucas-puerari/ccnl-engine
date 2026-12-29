"""Funzioni Locali dirigenti, art. 16 of the CCNL of 23 February 2026.

Hired on 1 January 2020, notice received on 2 March 2026: 74 completed
months, six years and two months, so four increments of 15 days on the 8
months of the first two years: 10 months, from 3 March 2026 to 2 January
2027 (306 days).  The ladder of a dirigente is that of its role.
"""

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
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2020, 1, 1)


def _notice(
    cause: TerminationCause, roles: frozenset[str] | None
) -> tuple[dict[str, str], list[str]]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="dirigenza-funzioni-locali-aran",
                level_code="DIRIGENTE",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    _HIRED, date(2026, 3, 20), cause, False
                ),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                roles=roles,
            ),
            employer=EmployerProfile(headcount=Headcount(50)),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(date(2026, 3, 2)),)),
        )
    )
    inputs = next(
        (
            {k: str(v) for k, v in d.inputs.items() if k.startswith("notice_")}
            for d in result.decisions
            if d.capability == "termination_notice"
            and d.reason_code == "notice_indemnity_due"
        ),
        {},
    )
    issues = [i.code for i in result.issues if i.capability == "termination_notice"]
    return inputs, issues


@pytest.mark.census("dirigenza-funzioni-locali-aran")
@pytest.mark.parametrize("role", ["ral", "pta"])
def test_the_dismissal_of_a_dirigente_with_six_years(role: str) -> None:
    """Ten months for RAL and PTA alike."""
    inputs, _ = _notice(TerminationCause.DISMISSAL, frozenset({role}))

    assert inputs == {
        "notice_first_day": "2026-03-03",
        "notice_last_day": "2027-01-02",
        "notice_days": "306",
    }


@pytest.mark.parametrize(
    "cause", [TerminationCause.DISMISSAL, TerminationCause.RESIGNATION]
)
def test_the_role_of_a_dirigente_is_asked(cause: TerminationCause) -> None:
    """RAL, PTA or secretary: unstated, the run names it."""
    assert _notice(cause, None) == ({}, ["notice_roles_unknown"])
