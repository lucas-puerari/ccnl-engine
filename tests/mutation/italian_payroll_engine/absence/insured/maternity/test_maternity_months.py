"""A maternity top-up due for months of the calendar, not a fixed 150 days.

"Per un periodo di cinque mesi" (Turismo art. 179 c. 1) ends the day before
the same day five months later, or with a month that has no such day.
"""

from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.insured.maternity.models import MaternityRules
from italian_payroll_engine.catalog.loaders import load_ccnl


def _rules() -> MaternityRules:
    work = load_ccnl("turismo-federalberghi").work_rules
    assert work is not None
    assert work.insured_absence is not None
    assert work.insured_absence.maternity is not None
    return work.insured_absence.maternity


@pytest.mark.parametrize(
    ("started_on", "end"),
    [
        (date(2026, 3, 1), date(2026, 7, 31)),
        (date(2026, 2, 1), date(2026, 6, 30)),
        (date(2026, 1, 15), date(2026, 6, 14)),
        (date(2025, 9, 28), date(2026, 2, 27)),
        (date(2025, 9, 30), date(2026, 2, 28)),
    ],
    ids=["153-days", "150-days", "151-days", "last-day-there", "no-such-day"],
)
def test_five_months_of_the_calendar(started_on: date, end: date) -> None:
    """The last day of the five months from the first of the leave."""
    assert _rules().integration_end(started_on) == end


def test_the_length_in_days() -> None:
    """150 days, the first one counted."""
    rules = _rules().model_copy(
        update={"integration_months": None, "integration_days": 150}
    )
    assert rules.integration_end(date(2026, 3, 1)) == date(2026, 7, 28)


def test_no_length_no_top_up() -> None:
    """A CCNL that tops up the holidays alone has no end to reckon."""
    rules = _rules().model_copy(update={"integration_months": None})
    assert rules.integration_end(date(2026, 3, 1)) is None


def test_days_or_months() -> None:
    """Two lengths together are refused."""
    data = _rules().model_dump() | {"integration_days": 150}
    with pytest.raises(ValidationError, match="days, months or the whole leave"):
        MaternityRules.model_validate(data)


def test_a_following_period_can_follow_the_months() -> None:
    """The months are a first period for the next one; no length is not."""
    follows = {"next_integration_rate": "0.5", "next_integration_days": 30}
    data = _rules().model_dump() | follows
    assert MaternityRules.model_validate(data).next_integration_days == 30
    with pytest.raises(ValidationError, match="requires a first period"):
        MaternityRules.model_validate(data | {"integration_months": None})
