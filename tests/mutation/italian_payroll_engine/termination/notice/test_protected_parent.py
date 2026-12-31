"""A resignation in the protected period of a parent (D.Lgs. 151/2001 art. 55)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.period.causes.types import NaspiCase
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.termination.notice.handlers import _cause
from italian_payroll_engine.termination.notice.period.rules import period_terms
from italian_payroll_engine.termination.notice.services import NoticeTerms

_HIRED = date(2016, 1, 1)
_ENDED = date(2026, 3, 10)


def _terms(cause: TerminationCause, *, protected: bool) -> NoticeTerms:
    return NoticeTerms(
        rules=None,
        level="4",
        seniority=None,
        ended_on=_ENDED,
        ended_by=cause,
        just_cause=None,
        permanent=True,
        monthly=Decimal(2000),
        yearly_payments=Decimal(14),
        rule="test",
        rule_version="test",
        protected_parent=protected,
    )


@pytest.mark.parametrize(
    ("case", "protected"),
    [
        (NaspiCase.PROTECTED_MATERNITY, True),
        (NaspiCase.ORDINARY, False),
        (None, False),
    ],
)
def test_the_period_states_whether_the_parent_is_protected(
    case: NaspiCase | None, *, protected: bool
) -> None:
    """Only the protected maternity case sets the protected parent."""
    period = EmploymentPeriod(
        _HIRED, _ENDED, TerminationCause.RESIGNATION, None, naspi_case=case
    )

    assert period_terms(period)["protected_parent"] is protected


def test_a_protected_resignation_has_a_just_cause() -> None:
    """The unstated just cause of a protected resignation is no question."""
    assert _cause(_terms(TerminationCause.RESIGNATION, protected=True)) == (
        TerminationCause.RESIGNATION,
        True,
    )


def test_a_protected_dismissal_still_asks_its_just_cause() -> None:
    """A dismissal of a protected parent states its own just cause."""
    stated = _cause(_terms(TerminationCause.DISMISSAL, protected=True))

    assert not isinstance(stated, tuple)
    assert [i.code for i in stated.issues] == ["notice_just_cause_unknown"]


def test_an_ordinary_resignation_asks_its_just_cause() -> None:
    """Without the protected period the just cause is a question."""
    stated = _cause(_terms(TerminationCause.RESIGNATION, protected=False))

    assert not isinstance(stated, tuple)
    assert [i.code for i in stated.issues] == ["notice_just_cause_unknown"]
