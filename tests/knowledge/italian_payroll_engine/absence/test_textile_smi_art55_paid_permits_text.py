"""SMI art. 55, signed 2022 PDF p. 73 and renewal PDF p. 16: family leave.

At level 3 in March 2026 the EUR 1,853.17 monthly ERN is already paid.
There are 22 working days (176 hours). Three eight-hour days without pay
would cost 1,853.17 x 24 / 176 = EUR 252.71. The signed paid permit
keeps the normal monthly wage whole.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def test_three_days_of_bereavement_keep_the_month_whole() -> None:
    """The signed permit preserves pay; without eligibility these hours cost money."""
    paid = regular_period(ccnl_id="tessile-smi", level_code="3", year=2026, month=3)
    unpaid = regular_period(
        ccnl_id="tessile-smi",
        level_code="3",
        year=2026,
        month=3,
        events=(
            AbsenceEvent(
                date(2026, 3, 10),
                Decimal(24),
                no_pay_due=True,
                suspends_accrual=False,
            ),
        ),
    )
    assert paid.period_gross == Decimal("1853.17")
    assert [
        item.amount for item in unpaid.pay_items if item.kind == "absence_deduction"
    ] == [Decimal("252.71")]
