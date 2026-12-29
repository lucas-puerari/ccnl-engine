"""Edilizia cooperative Art. 47: 88 hours of rest over 52 weeks of 36 hours."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.hourly.absorption.models import ShiftAbsorption
from italian_payroll_engine.compensation.hourly.absorption.rules import absorbed_hours
from italian_payroll_engine.events import ShiftWorkEvent
from italian_payroll_engine.working_time.event_kinds import ShiftKind

_CLAUSE = ShiftAbsorption(
    role="six", yearly_hours=Decimal(104), weekly_hours=Decimal(36)
)
_DAY = date(2026, 3, 10)


def _shift(hours: int) -> ShiftWorkEvent:
    return ShiftWorkEvent(_DAY, hours=Decimal(hours), kind=ShiftKind.DAY)


@pytest.mark.parametrize(
    ("clause", "roles", "hours"),
    [
        (_CLAUSE, frozenset({"six", "other"}), 3),
        (_CLAUSE, frozenset({"other"}), 0),
        (_CLAUSE, None, 0),
        (None, frozenset({"six"}), 0),
    ],
    ids=["role", "other_role", "no_role", "no_clause"],
)
def test_the_hours_absorbed(
    clause: ShiftAbsorption | None, roles: frozenset[str] | None, hours: int
) -> None:
    """Two hours a week: 36 and 18 hours are a week and a half."""
    events = (_shift(36), object(), _shift(18))
    assert absorbed_hours(clause, events, roles) == Decimal(hours)


def test_a_shift_stated_by_its_amount_absorbs_nothing() -> None:
    """The amount alone does not tell the hours."""
    paid = ShiftWorkEvent(_DAY, supplement_amount=Decimal(10))
    assert absorbed_hours(_CLAUSE, (paid,), frozenset({"six"})) == 0
