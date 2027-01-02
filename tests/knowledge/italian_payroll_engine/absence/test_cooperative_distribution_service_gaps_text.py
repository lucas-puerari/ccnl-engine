"""Cooperative distribution, CCNL 2011 arts. 164, 166, 167, 187 and 207.

Art. 166 c. 1 (CNEL 92765, p. 92) extends the sickness top-up to the injuries;
the declaration after art. 167 (p. 93) stops every indemnity at the normal net
pay. The INAIL indemnity bears no contributions: with 9.75667% of them on the
worker, one euro of it stands for 1.10811 of pay.
"""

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
    """1764.02/26 x 3 = 203.55; day 4 is 67.85 less INAIL 47.40 x 1.10811 = 52.52."""
    first = date(2026, 3, 9)
    assert _injury_on(first, date(2026, 3, 10)).amount == Decimal("67.85")
    assert _injury_on(first, date(2026, 3, 12)).amount == Decimal("203.55")
    fourth = _injury_on(first, date(2026, 3, 13))
    assert fourth.inputs["indemnity"] == Decimal("47.40")
    assert fourth.inputs["indemnity_advanced"] == "no"
    assert fourth.inputs["integration"] == Decimal("15.33")


def test_days_180_and_181() -> None:
    """Day 180: 67.85 less 59.25 x 1.10811 = 65.66; day 181 has no top-up."""
    first = date(2026, 1, 2)
    assert _injury_on(first, date(2026, 7, 1)).amount == Decimal("2.19")
    after = _injury_on(first, date(2026, 7, 2))
    assert after.amount == Decimal("2.19")
    assert after.inputs["indemnity"] == Decimal("118.49")


def test_hourly_deduction() -> None:
    """Art. 187: 1764.02/165 = 10.69 for one hour at 38 hours per week."""
    result = regular_period(
        ccnl_id=_AGREEMENT,
        month=3,
        events=(AbsenceEvent(date(2026, 3, 10), Decimal(1)),),
    )
    assert result.unpaid_absence_deduction == Decimal("10.69")


def test_a_day_of_unjustified_absence() -> None:
    """Art. 207 (p. 107): a day of pay, 1764.02/26 = 67.85."""
    result = regular_period(
        ccnl_id=_AGREEMENT,
        month=3,
        events=(AbsenceEvent(date(2026, 3, 10), Decimal("7.6"), working_days=1),),
    )
    assert result.unpaid_absence_deduction == Decimal("67.85")
