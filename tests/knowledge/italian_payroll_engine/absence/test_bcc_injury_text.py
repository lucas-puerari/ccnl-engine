"""Cooperative credit, signed coordinated agreement, art. 55 pp. 78-79."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import WorkInjuryEvent
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision

_AGREEMENT = "bcc-credito-cooperativo"
pytestmark = pytest.mark.census("bcc-credito-cooperativo")


def _injury(first: date, last: date) -> CalculationDecision:
    """Price an ordinary recognized uninterrupted injury.

    Returns:
        The injury decision for the month containing the last day.
    """
    result = regular_period(
        ccnl_id=_AGREEMENT,
        level_code="3AP3",
        month=last.month,
        events=(WorkInjuryEvent(first, last),),
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    return decision


def test_full_pay_less_direct_inail() -> None:
    """Three waiting days at 3059.49/26, not the statutory 60% alone."""
    paid = _injury(date(2026, 3, 9), date(2026, 3, 13))
    assert paid.inputs["carenza"] == Decimal("353.02")
    # 3059.49/160 x 40/6 x 13/12 x 60% = 82.86 direct INAIL.
    # The same daily wage quota (117.67) leaves 34.81 employer top-up.
    assert paid.inputs["indemnity"] == Decimal("82.86")
    assert paid.inputs["indemnity_advanced"] == "no"
    assert paid.inputs["integration"] == Decimal("34.81")


def test_single_event_six_calendar_months() -> None:
    """The July 1 quota still tops up; July 2-3 add only direct INAIL."""
    start = date(2026, 1, 1)
    last_covered = _injury(start, date(2026, 7, 1))
    later = _injury(start, date(2026, 7, 3))
    # 117.67 less 103.58 at the statutory 75% band leaves 14.09.
    assert last_covered.amount == later.amount == Decimal("14.09")
    assert later.inputs["indemnity"] == Decimal("310.73")
