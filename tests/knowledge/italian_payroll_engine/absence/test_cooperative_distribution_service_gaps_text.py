"""Cooperative distribution, CCNL 2011 arts. 164, 166, 187 and 207."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import AbsenceEvent, WorkInjuryEvent
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision

_AGREEMENT = "distribuzione-cooperativa-ancc"
pytestmark = pytest.mark.census("distribuzione-cooperativa-ancc")


def _injury_on(first: date, last: date) -> CalculationDecision:
    result = regular_period(
        ccnl_id=_AGREEMENT, month=last.month, events=(WorkInjuryEvent(first, last),)
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    return decision


def test_first_and_last_waiting_days_and_first_inail_day() -> None:
    """1764.02/26 x 3 = 203.55; day 4 is 67.85 less direct INAIL 47.40."""
    first = date(2026, 3, 9)
    assert _injury_on(first, date(2026, 3, 10)).amount == Decimal("67.85")
    assert _injury_on(first, date(2026, 3, 12)).amount == Decimal("203.55")
    fourth = _injury_on(first, date(2026, 3, 13))
    assert fourth.inputs["indemnity"] == Decimal("47.40")
    assert fourth.inputs["indemnity_advanced"] == "no"
    assert fourth.inputs["integration"] == Decimal("20.45")


def test_days_180_and_181() -> None:
    """Day 180: 67.85 less 59.25 INAIL; day 181 has no contractual top-up."""
    first = date(2026, 1, 2)
    assert _injury_on(first, date(2026, 7, 1)).amount == Decimal("8.60")
    after = _injury_on(first, date(2026, 7, 2))
    assert after.amount == Decimal("8.60")
    assert after.inputs["indemnity"] == Decimal("118.49")


def test_hourly_deduction() -> None:
    """Art. 187: 1764.02/165 = 10.69 for one hour at 38 hours per week."""
    result = regular_period(
        ccnl_id=_AGREEMENT,
        month=3,
        events=(AbsenceEvent(date(2026, 3, 10), Decimal(1)),),
    )
    assert result.unpaid_absence_deduction == Decimal("10.69")
