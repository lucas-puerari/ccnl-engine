"""Lavoro domestico art. 40: the notice by weekly hours and service.

"per i rapporti non inferiori a 25 ore settimanali: fino a 5 anni [...] 15
giorni di calendario; oltre i 5 anni [...] 30 giorni di calendario. I
suddetti termini saranno ridotti del 50% nel caso di dimissioni [...] Per i
rapporti inferiori alle 25 ore settimanali: fino a 2 anni [...] 8 giorni di
calendario; oltre i 2 anni [...] 15 giorni di calendario."  A household is
not a withholding agent: it withholds no tax on the indemnity.
"""

from __future__ import annotations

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
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.employment.fact.inputs import (
    WeeklyHours,
)
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.termination.notice.band.services import _unstated
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from italian_payroll_engine.withholding.agent.rules import NOT_WITHHOLDING_AGENT
from tests.mutation.italian_payroll_engine.termination.notice.test_worker import (
    _terms,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_NON = "lavoro-domestico-non-convivente"


def _run(
    hours: int,
    cause: TerminationCause,
    hired: date = date(2025, 1, 1),
    ccnl: str = _NON,
) -> PeriodResult:
    """Return the March 2026 run of an act on 2 March, effective at once.

    Returns:
        The result of level B, hired on ``hired``.
    """
    received = date(2026, 3, 2)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=ccnl,
                level_code="B",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, received, cause, False),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                weekly_hours=WeeklyHours(Decimal(hours)),
            ),
            employer=EmployerProfile(headcount=Headcount(1)),
            facts=PeriodFacts(
                events=(NoticeIndemnityEvent(received),),
                contributable_hours=ContributableHours(Decimal(hours)),
            ),
        )
    )


def _notice(result: PeriodResult) -> dict[str, object]:
    (due,) = (
        d
        for d in result.decisions
        if d.capability == "termination_notice"
        and d.reason_code == "notice_indemnity_due"
    )
    return dict(due.inputs)


@pytest.mark.parametrize(
    ("hours", "hired", "days"),
    [
        (20, date(2025, 1, 1), "8"),  # below 25 hours, up to 2 years
        (20, date(2023, 1, 1), "15"),  # below 25 hours, beyond 2 years
        (25, date(2025, 1, 1), "15"),  # 25 hours, up to 5 years
        (30, date(2020, 1, 1), "30"),  # beyond 5 years
        (25, date(2021, 2, 20), "15"),  # 60 months and 10 days: 5 years
        (25, date(2021, 2, 10), "30"),  # 60 months and 20 days: a 61st month
    ],
)
def test_the_dismissal_notice_by_weekly_hours_and_service(
    hours: int, hired: date, days: str
) -> None:
    """The bands of art. 40 c. 1, from the day after the act."""
    inputs = _notice(_run(hours, _D, hired))

    assert inputs["notice_days"] == days
    assert inputs["notice_first_day"] == "2026-03-03"


def test_a_household_withholds_no_tax_on_the_indemnity() -> None:
    """No rate is asked: the worker declares the indemnity."""
    result = _run(30, _D)
    reasons = {
        d.reason_code for d in result.decisions if d.capability == "termination_notice"
    }

    assert NOT_WITHHOLDING_AGENT in reasons
    assert "notice_indemnity_tax_rate_unknown" not in {i.code for i in result.issues}


@pytest.mark.parametrize(
    "ccnl",
    [
        _NON,
        "lavoro-domestico-convivente",
        "lavoro-domestico-convivente-orario-ridotto",
    ],
)
def test_the_resignation_is_halved_from_25_hours(ccnl: str) -> None:
    """Fifteen days halved are 7.5, rounded down: the worker owes 7."""
    result = _run(30, _R, ccnl=ccnl)
    (owed,) = (i for i in result.issues if i.code == "notice_owed_by_worker")

    assert "for 7 unworked days" in owed.message


def test_the_weekly_hours_are_asked() -> None:
    """A CCNL of bands by hours, without the hours: the issue names them."""
    work = load_ccnl(_NON).work_rules
    assert work is not None
    effect = _unstated(_terms(rules=work.notice, level="B"))

    assert effect is not None
    (issue,) = effect.issues
    assert (issue.code, issue.fact) == ("notice_weekly_hours_unknown", "weekly_hours")
