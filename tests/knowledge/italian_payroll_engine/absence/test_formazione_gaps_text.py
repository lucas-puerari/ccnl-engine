"""Formazione professionale, signed CCNL 2024-2027, PDF pp. 42, 54 and 58."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import AbsenceEvent, WorkInjuryEvent
from tests.knowledge.italian_payroll_engine.support import regular_period

_AGREEMENT = "formazione-professionale"
pytestmark = pytest.mark.census("formazione-professionale")


def test_injury_waiting_and_direct_inail() -> None:
    """Art. 51/49: 3 x 2057.63/26 = 237.42; 79.14 - 51.44 = 27.70."""
    result = regular_period(
        ccnl_id=_AGREEMENT,
        level_code="V",
        month=3,
        events=(WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 13)),),
    )
    (injury,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    assert injury.inputs["carenza"] == Decimal("237.42")
    # INAIL: 2057.63 / 156 x 36/6 x 13/12 x 60% = 51.44.
    assert injury.inputs["indemnity"] == Decimal("51.44")
    assert injury.inputs["indemnity_advanced"] == "no"
    assert injury.inputs["integration"] == Decimal("27.70")


def test_signed_hourly_and_daily_quota() -> None:
    """Art. 28: 2057.63/156 = 13.19 hourly; the 79.14 daily quota stays gated."""
    day = date(2026, 3, 10)
    hourly = regular_period(
        ccnl_id=_AGREEMENT,
        level_code="V",
        month=3,
        events=(AbsenceEvent(day, Decimal(1)),),
    )
    assert hourly.unpaid_absence_deduction == Decimal("13.19")
    with pytest.raises(MissingRuleError, match="absence rule is not verified"):
        regular_period(
            ccnl_id=_AGREEMENT,
            level_code="V",
            month=3,
            events=(AbsenceEvent(day, Decimal("7.2"), working_days=1),),
        )
