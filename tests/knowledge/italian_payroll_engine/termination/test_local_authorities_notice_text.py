"""March 2026 Local Authorities notice from the 2022-2024 CCNL.

Art. 39(1-4), (8-9), PDF pp. 55-56: Istruttore notice uses 2,019.63
of salary, 32.06 of compartment allowance and 2,019.63/12 of thirteenth,
or 2,219.9925 a month. Two, three and four months owe 4,439.99,
6,659.98 and 8,879.97. A resignation owes one half of the same term.
Art. 52(4), pp. 72-73: a fixed term of 46 days gives four notice days
for dismissal (296.00 at 1/30 per day), two for resignation (148.00).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    Permanent,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("funzioni-locali-aran")

_EXIT = date(2026, 3, 31)
_DISMISS = TerminationCause.DISMISSAL
_RESIGN = TerminationCause.RESIGNATION


def _run(
    hired: date,
    cause: TerminationCause | None,
    *,
    term: date | None = None,
    trial: date | None = None,
    just_cause: bool = False,
) -> PeriodResult:
    """Return the Istruttore's final March payroll.

    Returns:
        The payroll with the stated exit and any pay in lieu.
    """
    events = (
        ()
        if cause is None
        else (NoticeIndemnityEvent(_EXIT, withheld_from_worker=cause == _RESIGN),)
    )
    return commercio_run(
        *events,
        ccnl_id="funzioni-locali-aran",
        level_code="ISTRUTTORI",
        category=WorkerCategory.IMPIEGATO,
        contract_type=Permanent() if term is None else FixedTerm(term_ends_on=term),
        employment_period=EmploymentPeriod(
            hired,
            _EXIT,
            ended_by=cause,
            just_cause=just_cause if cause in (_DISMISS, _RESIGN) else None,
            probation_until=trial,
        ),
    )


@pytest.mark.parametrize(
    ("hire", "last", "amount"),
    [
        (date(2021, 3, 31), "2026-05-31", "4439.99"),
        (date(2021, 3, 30), "2026-06-30", "6659.98"),
        (date(2016, 3, 31), "2026-06-30", "6659.98"),
        (date(2016, 3, 30), "2026-07-31", "8879.97"),
    ],
    ids=["five-years", "over-five", "ten-years", "over-ten"],
)
def test_employer_ladder(hire: date, last: str, amount: str) -> None:
    """Apply both inclusive ceilings and start on the day after notice."""
    (decision,) = [
        d
        for d in _run(hire, _DISMISS).decisions
        if d.reason_code == "notice_indemnity_due"
    ]
    assert decision.inputs["notice_first_day"] == "2026-04-01"
    assert decision.inputs["notice_last_day"] == last
    assert decision.inputs["monthly_pay"] == Decimal("2219.9925")
    assert decision.amount == Decimal(amount)


@pytest.mark.parametrize(
    ("hire", "days", "amount"),
    [
        (date(2021, 3, 31), "30", "2219.99"),
        (date(2021, 3, 30), "45", "3329.99"),
        (date(2016, 3, 30), "61", "4439.99"),
    ],
    ids=["one-month", "month-and-half", "two-months"],
)
def test_resignation_halves_employer_notice(hire: date, days: str, amount: str) -> None:
    """One, one and a half, and two months at the same monthly pay."""
    (decision,) = [
        d
        for d in _run(hire, _RESIGN).decisions
        if d.reason_code == "notice_withheld_from_worker"
    ]
    assert decision.inputs["unworked_days"] == days
    assert decision.amount == Decimal(amount)


@pytest.mark.parametrize(
    ("cause", "term", "days", "amount"),
    [
        (_DISMISS, date(2026, 4, 15), "4", "296.00"),
        (_RESIGN, date(2026, 4, 15), "2", "148.00"),
        (_DISMISS, date(2027, 10, 1), "30", "2219.99"),
    ],
    ids=["employer-partial-block", "worker-rounded-half", "long-term-cap"],
)
def test_fixed_term_early_notice(
    cause: TerminationCause, term: date, days: str, amount: str
) -> None:
    """Use the contracted days rather than the days served; cap a long term."""
    (decision,) = [
        d
        for d in _run(date(2026, 3, 1), cause, term=term).decisions
        if d.reason_code in ("notice_indemnity_due", "notice_withheld_from_worker")
    ]
    assert decision.inputs["unworked_days"] == days
    assert decision.amount == Decimal(amount)


def test_fixed_term_expires_without_notice() -> None:
    """Art. 51(10), PDF p. 69: normal expiry pays zero notice."""
    result = _run(date(2026, 3, 1), None, term=_EXIT)
    assert not any(d.capability == "termination_notice" for d in result.decisions)
    assert not any(i.capability == "termination_notice" for i in result.issues)


def test_exit_after_half_of_probation_has_no_notice() -> None:
    """Art. 21(6), PDF p. 32: month five of six in probation pays zero notice."""
    result = _run(date(2025, 11, 1), _DISMISS, trial=date(2026, 4, 30))
    (decision,) = [d for d in result.decisions if d.capability == "termination_notice"]
    assert decision.reason_code == "notice_not_owed_in_probation"
    assert decision.amount == Decimal(0)


def test_death_notice_pays_the_employer_band() -> None:
    """Art. 39(8), PDF p. 56: two months for a survivor at five years."""
    result = _run(date(2021, 3, 31), TerminationCause.DEATH)
    (decision,) = [
        d for d in result.decisions if d.reason_code == "notice_indemnity_due"
    ]
    assert decision.amount == Decimal("4439.99")


def test_disciplinary_dismissal_with_notice() -> None:
    """2019-2021 Art. 72(9)(1), p. 91: the notified sanction owes 4,439.99."""
    result = _run(date(2021, 3, 31), _DISMISS, just_cause=False)
    (decision,) = [
        d for d in result.decisions if d.reason_code == "notice_indemnity_due"
    ]
    assert decision.amount == Decimal("4439.99")


def test_disciplinary_dismissal_without_notice() -> None:
    """2019-2021 Art. 72(9)(2), p. 92: no notice is due on that sanction."""
    result = _run(date(2021, 3, 31), _DISMISS, just_cause=True)
    (decision,) = [d for d in result.decisions if d.capability == "termination_notice"]
    assert decision.amount == Decimal(0)
