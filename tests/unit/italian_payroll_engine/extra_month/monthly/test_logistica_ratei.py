"""The ratei a craft firm of Logistica pays with the month, by written consent."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import MonthlyRateiEvent
from italian_payroll_engine.extra_month.monthly.rules import monthly_days


def _consent(month: int) -> MonthlyRateiEvent:
    return MonthlyRateiEvent(date(2026, month, 15))


def test_the_days_of_a_month_paid_so() -> None:
    """Every day of the month of the event, and no other event counts."""
    days = monthly_days([_consent(2)])

    assert days == {date(2026, 2, day) for day in range(1, 29)}
    assert monthly_days(()) == frozenset()


def test_the_date_must_be_a_date() -> None:
    """A text in place of the day is refused by the name of the field."""
    with pytest.raises(InvalidInputError, match=r"MonthlyRateiEvent\.event_date"):
        MonthlyRateiEvent("2026-06-01")  # type: ignore[arg-type]
