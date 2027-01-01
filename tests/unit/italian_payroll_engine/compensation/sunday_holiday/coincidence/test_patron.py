"""Logistica Confetra art. 60 c. 2: the patron saint holiday on a Saturday."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.sunday_holiday.coincidence.rules import (
    patron_day,
)
from italian_payroll_engine.employment.rest_day.models import RestDays
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository


@pytest.mark.parametrize(
    ("patron", "expected"),
    [
        ("09-20", date(2026, 9, 20)),
        ("09-19", date(2026, 9, 19)),
        ("08-15", date(2026, 8, 15)),
        ("09-18", None),
        ("02-29", None),
    ],
    ids=["sunday", "saturday", "on-another-holiday", "weekday", "no-such-day"],
)
def test_patron_day_triggers(patron: str, expected: date | None) -> None:
    """The rest day, a Saturday or another holiday; not a day 2026 lacks."""
    clause = load_ccnl("logistica-trasporto-confetra").work_rules
    assert clause is not None
    holidays = BundledKnowledgeRepository().load_national_holidays().holidays
    dated = [(h, h.on(2026)) for h in holidays]
    got = patron_day(clause.sunday_holidays, patron, 2026, dated, rest_day=RestDays(6))
    assert got == expected
