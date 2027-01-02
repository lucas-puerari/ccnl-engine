"""A missing fact stops the notice the employer owes."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.termination.notice.band.services import _employer_period
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from tests.unit.italian_payroll_engine.termination.notice.builders import (
    notice_terms_of,
)


@pytest.mark.parametrize(
    ("changes", "code"),
    [
        ({"rules": None}, "notice_rule_missing"),
        ({"seniority": None}, "notice_seniority_unknown"),
    ],
    ids=["no_notice", "no_service"],
)
def test_without_a_band_the_period_is_the_issue(
    changes: dict[str, object], code: str
) -> None:
    """No period: the effect carries the issue that leaves the indemnity out."""
    found = _employer_period(
        NoticeIndemnityEvent(date(2026, 3, 10)),
        notice_terms_of(ended_by=TerminationCause.DISMISSAL, **changes),
        TerminationCause.DISMISSAL,
        date(2026, 3, 31),
    )

    assert isinstance(found, EventEffect)
    assert found.decisions == []
    assert [(i.code, i.blocks) for i in found.issues] == [(code, True)]
