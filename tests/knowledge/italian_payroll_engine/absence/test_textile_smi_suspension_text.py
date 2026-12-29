"""SMI arts. 45 and 73, signed 2022 PDF pp. 67 and 85.

A three-day disciplinary suspension is the ceiling. At level 3 in
March 2026 the national monthly minimum is EUR 1853.17 (renewal p. 37);
22 weekdays x 8 hours make 176 hours. Three days of eight hours each
cost 1853.17 x 24 / 176 = EUR 252.705, rounded EUR 252.71.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def test_three_days_of_disciplinary_suspension_are_unpaid() -> None:
    """The signed ceiling is three days; the hourly deduction uses March."""
    suspension = AbsenceEvent(
        date(2026, 3, 10),
        Decimal(24),
        end_date=date(2026, 3, 12),
        working_days=3,
        no_pay_due=True,
        reason="disciplinary_suspension",
    )
    result = regular_period(
        ccnl_id="tessile-smi", level_code="3", year=2026, month=3, events=(suspension,)
    )
    assert [
        item.amount for item in result.pay_items if item.kind == "absence_deduction"
    ] == [Decimal("252.71")]
