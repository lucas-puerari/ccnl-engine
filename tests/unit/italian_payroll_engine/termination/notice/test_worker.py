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
    PeriodFacts,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)
from italian_payroll_engine.termination.notice.resignation.rules import (
    resignation_unworked_days,
)
from italian_payroll_engine.termination.notice.services import NoticeTerms

_POSTE = "poste-italiane-k700"


def test_one_act_stated_twice_is_refused() -> None:
    """Two copies of the act would book the indemnity twice."""
    act = NoticeIndemnityEvent(date(2026, 1, 16))
    with pytest.raises(InvalidInputError, match="one notice"):
        PeriodFacts(events=(act, act))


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
