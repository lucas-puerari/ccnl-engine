"""ABI art. 61, signed coordinated PDF pp. 156-157, ex-holiday permits.

In 2026 the abolished dates are 19 March, 14 May, 4 and 29 June.
For an area worker on a five-day week each qualifying date earns 7.4
hours. Art. 61(3) pays an unused day by February of the next year at
13 monthly instalments times the last monthly pay divided by 360.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.events import LeaveBucket, LeaveTakenEvent
from ccnl_engine.inputs import LeaveBalance
from tests.knowledge.ccnl_engine.balance.builders import fresh_tax_year
from tests.knowledge.ccnl_engine.employment.builders import amounts, commercio_run

pytestmark = pytest.mark.census("bancari-abi")


def test_qualifying_ex_holiday_credits_one_paid_day() -> None:
    """19 March 2026 is a Thursday: one qualifying day earns 7.4 hours."""
    result = commercio_run(ccnl_id="bancari-abi", level_code="3A1", month=3)
    balance = next(
        b for b in result.leave_balances if b.bucket is LeaveBucket.EX_FESTIVITA
    )
    assert balance.accrued == Decimal("7.4")


def test_higher_area_level_keeps_its_ex_holiday_credit() -> None:
    """The level-specific 3A4 leave rules also credit 7.4 hours on 19 March."""
    result = commercio_run(ccnl_id="bancari-abi", level_code="3A4", month=3)
    balance = next(
        b for b in result.leave_balances if b.bucket is LeaveBucket.EX_FESTIVITA
    )
    assert balance.accrued == Decimal("7.4")


def test_ex_holiday_taken_preserves_monthly_pay() -> None:
    """Taking the 19 March day preserves 2742.34 + 2 * 24.77 = 2791.88."""
    result = commercio_run(
        LeaveTakenEvent(date(2026, 3, 19), LeaveBucket.EX_FESTIVITA, Decimal("7.4")),
        ccnl_id="bancari-abi",
        level_code="3A1",
        month=3,
    )
    assert result.period_gross == Decimal("2791.88")


def test_unused_ex_holiday_is_paid_in_february() -> None:
    """2025 last pay 2715.28 + 2 * 24.77 = 2764.82; *13/360 = 99.84."""
    left = (
        LeaveBalance(LeaveBucket.EX_FESTIVITA, 2025, Decimal("7.4") * 12, Decimal(0)),
    )
    result = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        month=2,
        opening=fresh_tax_year(2026, leave_balances=left),
    )
    assert amounts(result, "leave_") == [Decimal("99.84")]
