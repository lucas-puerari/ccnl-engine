"""Approved leave fills the payroll treatment and checks the calendar cap."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.named.rules import with_named_leaves
from italian_payroll_engine.absence.paid.models import AbsenceReason
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import AbsenceEvent

_CCNL = "panificazione-artigianato-confartigianato"
_REASON = "sickness_unpaid_extension"


def _leave(end: date | None, due: bool | None = None) -> AbsenceEvent:
    """Start at a month end whose anniversary falls in a shorter month.

    Returns:
        The approved leave with the supplied last day and pay fact.
    """
    return AbsenceEvent(
        date(2026, 1, 31), Decimal(8), end_date=end, reason=_REASON, no_pay_due=due
    )


@pytest.mark.parametrize("end", [None, date(2026, 4, 30)])
def test_approved_days_are_unpaid_and_do_not_accrue(end: date | None) -> None:
    """April 30 is the last possible day for the three-month approval."""
    (event,) = with_named_leaves((_leave(end),), load_ccnl(_CCNL))
    assert isinstance(event, AbsenceEvent)
    assert event.no_pay_due is True
    assert event.suspends_accrual is True


def test_a_day_after_the_calendar_cap_is_not_authorised() -> None:
    """May 1 cannot be part of the approval that started on January 31."""
    with pytest.raises(InvalidInputError, match="3 calendar months"):
        with_named_leaves((_leave(date(2026, 5, 1)),), load_ccnl(_CCNL))


def test_approved_unpaid_leave_cannot_state_paid_status() -> None:
    """A contradiction in the caller's facts is not silently overridden."""
    with pytest.raises(InvalidInputError, match="is unpaid"):
        with_named_leaves((_leave(None, False),), load_ccnl(_CCNL))


def test_approved_leave_rule_must_suspend_accrual() -> None:
    """A shared-pay or accruing rule cannot define this type of leave."""
    rules = load_ccnl(_CCNL).work_rules
    assert rules is not None
    assert rules.absence_rules is not None
    clause = next(r for r in rules.absence_rules.reasons if r.reason == _REASON)
    with pytest.raises(
        ValidationError, match="approved unpaid leave must suspend accrual"
    ):
        AbsenceReason.model_validate({**clause.model_dump(), "suspends_accrual": False})
