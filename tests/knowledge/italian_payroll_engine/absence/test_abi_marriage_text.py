"""Signed coordinated ABI art. 64(6), PDF p. 168, CNEL 221747."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.events import DisabilityPermitEvent, InsuredPermitKind
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("bancari-abi")


def test_fifteen_consecutive_calendar_days_of_marriage_keep_the_salary() -> None:
    """2-16 March: 15 calendar days, 3A1 March stipendio EUR 2,742.34.

    Without paid leave 11 weekdays at EUR 99.03 would lose EUR 1,089.33.
    Marriage is not deducted from annual ferie.
    """
    days = tuple(date(2026, 3, 2) + timedelta(days=n) for n in range(15))
    wedding = DisabilityPermitEvent(days, kind=InsuredPermitKind.MARRIAGE)
    assert regular_period(
        ccnl_id="bancari-abi", level_code="3A1", month=3, events=(wedding,)
    ).period_gross == Decimal("2742.34")
