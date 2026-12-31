"""Notices the employer does not owe, and the months of a notice.

Poste Italiane level D (art. 83, PDF p. 151): two months of notice up to
five years of service, halved for a resignation, from the 1st or the 16th.

- One act stated twice is refused: one termination, one notice.
- An act received within the stated probation owes no notice.
- An apprenticeship without a term is open-ended: Cooperative sociali C2
  pays its notice (one month, 1,521.45).
- Two months of notice are two monthly pays, 2 x 2,147.72 = 4,295.43,
  whether they fall in February and March or in July and August.
- A resignation received on 30 December 2025, worked to 31 January 2026,
  settles its month of notice; one effective on 31 January owes it.
"""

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
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)
from italian_payroll_engine.termination.notice.resignation.rules import (
    resignation_unworked_days,
)
from italian_payroll_engine.termination.notice.services import NoticeTerms

_POSTE = "poste-italiane-k700"


def _notice(
    ended: date,
    received: date,
    *,
    ccnl: str = _POSTE,
    level: str = "D",
    started: date = date(2025, 1, 1),
    cause: TerminationCause = TerminationCause.DISMISSAL,
    probation: date | None = None,
    contract: Permanent | Apprentice | None = None,
) -> tuple[list[tuple[str, Decimal | None]], set[str]]:
    period = EmploymentPeriod(
        started, ended, ended_by=cause, just_cause=False, probation_until=probation
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(ended.year, ended.month),
            payment_date=ended,
            employment=Employment(
                ccnl_id=ccnl,
                level_code=level,
                contract_type=contract or Permanent(),
                employment_period=period,
                seniority=SeniorityFact.since(
                    started, SenioritySource.EMPLOYER_RECORDS
                ),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(1000)),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(received),)),
        )
    )
    decisions = [
        (d.reason_code, d.amount)
        for d in result.decisions
        if d.capability == "termination_notice"
        and d.reason_code.startswith("notice_")
        and d.reason_code != "notice_indemnity_tax_rate_unknown"
    ]
    return decisions, {i.code for i in result.issues}


def test_one_act_stated_twice_is_refused() -> None:
    """Two copies of the act would book the indemnity twice."""
    act = NoticeIndemnityEvent(date(2026, 1, 16))
    with pytest.raises(InvalidInputError, match="one notice"):
        PeriodFacts(events=(act, act))


def test_an_act_within_the_probation_owes_no_notice() -> None:
    """Probation to 20 January, dismissal on the 16th: nothing owed."""
    decisions, _ = _notice(
        date(2026, 1, 16),
        date(2026, 1, 16),
        started=date(2026, 1, 1),
        probation=date(2026, 1, 20),
    )
    assert decisions == [("notice_not_owed_in_probation", Decimal(0))]


def test_an_open_ended_apprentice_is_paid_the_notice() -> None:
    """Cooperative sociali C2, apprentice without a term: one month."""
    decisions, _ = _notice(
        date(2026, 1, 16),
        date(2026, 1, 16),
        ccnl="cooperative-sociali",
        level="C2",
        contract=Apprentice(0, track="professionalizzante_18m", fixed_term=False),
    )
    assert decisions == [("notice_indemnity_due", Decimal("1521.45"))]


@pytest.mark.parametrize("ended", [date(2026, 1, 31), date(2026, 6, 30)])
def test_two_months_of_notice_are_two_monthly_pays(ended: date) -> None:
    """February and March pay what July and August pay."""
    decisions, _ = _notice(ended, ended)
    assert decisions == [("notice_indemnity_due", Decimal("4295.43"))]


@pytest.mark.parametrize(
    ("received", "decisions", "owed"),
    [
        (date(2025, 12, 30), [("notice_worked", Decimal(0))], False),
        (date(2026, 1, 31), [], True),
    ],
    ids=["worked", "not_worked"],
)
def test_a_resignation_owes_only_the_notice_not_worked(
    received: date, decisions: list[tuple[str, Decimal]], owed: bool
) -> None:
    """Worked in full, nothing; effective at once, the worker owes it."""
    found, issues = _notice(
        date(2026, 1, 31), received, cause=TerminationCause.RESIGNATION
    )
    assert found == decisions
    assert ("notice_owed_by_worker" in issues) is owed


def _terms(**changes: object) -> NoticeTerms:
    """Return the terms of a Poste level D resignation, with ``changes``.

    Returns:
        The notice terms.
    """
    rules = load_ccnl(_POSTE).work_rules
    assert rules is not None
    base: dict[str, object] = {
        "rules": rules.notice,
        "level": "D",
        "seniority": SeniorityFact.since(
            date(2025, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        "ended_on": date(2026, 1, 31),
        "ended_by": TerminationCause.RESIGNATION,
        "just_cause": False,
        "permanent": True,
        "monthly": Decimal(2000),
        "yearly_payments": Decimal(14),
        "rule": "test",
        "rule_version": "test",
    }
    base.update(changes)
    return NoticeTerms(**base)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "changes",
    [{"seniority": None}, {"level": "unknown"}],
    ids=["seniority_not_stated", "no_band_for_the_level"],
)
def test_without_a_band_the_unworked_days_are_unknown(
    changes: dict[str, object],
) -> None:
    """No seniority or no band: the days left are not known."""
    event = NoticeIndemnityEvent(date(2025, 12, 30))

    assert (
        resignation_unworked_days(event, _terms(**changes), date(2026, 1, 31)) is None
    )
