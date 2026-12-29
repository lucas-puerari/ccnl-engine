"""The ferie of an earlier run still defer the notice (review M25).

FIAVET art. 190 c. 4: "il preavviso non può avere inizio né durante la
malattia né durante le ferie".  Level 4, dismissal received on 14 February
2026, ferie on 16 and 17 February in the February run, employment ended on
7 March.  The notice would start on the 16th; the ferie move it to 1 March,
so it runs to 20 March and 13 days are not worked.  The February ferie are
in the state the March run opens with, so the year plan and a resumed
plan reach the same notice.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
)
from italian_payroll_engine.events import LeaveTakenEvent, NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)
from italian_payroll_engine.leave.types import LeaveBucket

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_ENGINE = PayrollEngine.bundled()
_START = date(2025, 1, 1)


def _plan(*, ferie: bool) -> CompetenceYearPlan:
    employment = Employment(
        ccnl_id="agenzie-viaggio-fiavet",
        level_code="4",
        contract_type=Permanent(),
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(
            _START, date(2026, 3, 7), TerminationCause.DISMISSAL, False
        ),
        seniority=SeniorityFact.since(_START, SenioritySource.EMPLOYER_RECORDS),
    )
    plan = CompetenceYearPlan(
        year=2026, employment=employment, employer=EmployerProfile(Headcount(50))
    ).with_events(3, NoticeIndemnityEvent(date(2026, 2, 14)))
    if ferie:
        plan = plan.with_events(
            2, LeaveTakenEvent(date(2026, 2, 16), LeaveBucket.FERIE, Decimal(2))
        )
    return plan


def _notice(result: PeriodResult) -> tuple[str, str, str, str]:
    (decision,) = (
        d
        for d in result.decisions
        if d.capability == "termination_notice"
        and d.reason_code.startswith("notice_")
        and "notice_first_day" in d.inputs
    )
    return (
        decision.reason_code,
        str(decision.inputs["notice_first_day"]),
        str(decision.inputs["notice_last_day"]),
        str(decision.inputs["unworked_days"]),
    )


def test_the_february_ferie_defer_the_march_notice() -> None:
    """Without ferie the notice is worked; with them 13 days are left."""
    plain = _ENGINE.calculate_competence_year(_plan(ferie=False)).period_results[-1]
    deferred = _ENGINE.calculate_competence_year(_plan(ferie=True)).period_results[-1]

    assert _notice(plain) == ("notice_worked", "2026-02-16", "2026-03-07", "0")
    assert _notice(deferred) == (
        "notice_indemnity_due",
        "2026-03-01",
        "2026-03-20",
        "13",
    )


def test_a_resumed_plan_sees_the_ferie_of_the_closed_run() -> None:
    """February closed with calculate_next_period, then March on its state."""
    plan = _plan(ferie=True)
    state = None
    for _ in range(2):
        state = _ENGINE.calculate_next_period(plan, state).closing_state
    assert state is not None
    assert state.accrual.ferie_spans == ((date(2026, 2, 16), date(2026, 2, 17)),)

    march = _ENGINE.calculate_next_period(plan, state)

    assert _notice(march)[1:] == ("2026-03-01", "2026-03-20", "13")
