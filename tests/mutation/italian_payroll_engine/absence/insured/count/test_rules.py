"""A maternity leave passed in more than one event."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.count.rules import (
    counted_from,
    first_day_notice,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import MaternityLeaveEvent

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.maternity.models import MaternityRules


def _rules() -> MaternityRules:
    work = load_ccnl("turismo-federalberghi").work_rules
    assert work is not None
    assert work.insured_absence is not None
    assert work.insured_absence.maternity is not None
    return work.insured_absence.maternity


def test_the_count_starts_with_the_leave() -> None:
    """The stated first day, or the one of the event."""
    whole = MaternityLeaveEvent(date(2026, 5, 11), date(2026, 7, 31))
    part = MaternityLeaveEvent(
        date(2026, 5, 11), date(2026, 7, 31), first_day_of_leave=date(2026, 3, 1)
    )
    assert counted_from(whole) == date(2026, 5, 11)
    assert counted_from(part) == date(2026, 3, 1)


def test_the_notice_names_the_day_assumed() -> None:
    """It does not block the payment."""
    event = MaternityLeaveEvent(date(2026, 5, 11), date(2026, 7, 31))
    (issue,) = first_day_notice(event, _rules(), topped_up=True)

    assert issue.code == "maternity_first_day_assumed"
    assert issue.capability == "maternity_leave"
    assert issue.message == (
        "the CCNL tops up 5 months of the leave, counted here from 2026-05-11: "
        "if an earlier event holds the first part of the same leave, state "
        "MaternityLeaveEvent.first_day_of_leave"
    )
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.cause is IssueCause.CONDITION
    assert not issue.blocks


@pytest.mark.parametrize(
    ("last", "asked"),
    [(date(2026, 7, 30), 1), (date(2026, 7, 31), 0), (date(2026, 8, 1), 0)],
    ids=["a-day-short", "five-months", "longer"],
)
def test_a_leave_of_the_whole_length_asks_nothing(last: date, asked: int) -> None:
    """1 March to 31 July holds the five months itself."""
    event = MaternityLeaveEvent(date(2026, 3, 1), last)
    assert len(first_day_notice(event, _rules(), topped_up=True)) == asked


def test_nothing_to_ask() -> None:
    """No top-up, no rule, days in place of months, or a stated first day."""
    event = MaternityLeaveEvent(date(2026, 5, 11), date(2026, 7, 31))
    stated = MaternityLeaveEvent(
        date(2026, 5, 11), date(2026, 7, 31), first_day_of_leave=date(2026, 5, 11)
    )
    assert first_day_notice(event, _rules(), topped_up=False) == ()
    assert first_day_notice(event, None, topped_up=True) == ()
    days = _rules().model_copy(
        update={"integration_months": None, "integration_days": 150}
    )
    assert first_day_notice(event, days, topped_up=True) == ()
    assert first_day_notice(stated, _rules(), topped_up=True) == ()


def test_the_first_day_is_a_date_not_after_the_event() -> None:
    """A later day, or no date at all, is refused on its field."""
    with pytest.raises(InvalidInputError, match="must not follow") as late:
        MaternityLeaveEvent(
            date(2026, 5, 11), date(2026, 7, 31), first_day_of_leave=date(2026, 5, 12)
        )
    assert late.value.field == "MaternityLeaveEvent.first_day_of_leave"
    assert late.value.feature == "maternity_leave"
    with pytest.raises(InvalidInputError) as text:
        MaternityLeaveEvent(
            date(2026, 5, 11),
            date(2026, 7, 31),
            first_day_of_leave="2026-03-01",  # type: ignore[arg-type]
        )
    assert text.value.field == "MaternityLeaveEvent.first_day_of_leave"
    assert text.value.feature == "maternity_leave"
