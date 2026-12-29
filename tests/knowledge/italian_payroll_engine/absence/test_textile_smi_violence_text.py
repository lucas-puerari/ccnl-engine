"""SMI renewal art. 55, signed PDF p. 17: one employer-paid extra month.

The 90 statutory days are INPS-funded. Five working days after those
90 are paid by the employer: level 3 March 2026 monthly ERN 1,853.17,
so five days at one twenty-sixth cost 1,853.17 x 5 / 26 = 356.38.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import GenderViolenceLeaveEvent, InpsSicknessBase
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def test_the_employer_pays_the_extra_calendar_month() -> None:
    """After 90 INPS days, five days have an employer-funded full-pay item."""
    days = tuple(date(2026, 3, n) for n in range(2, 7))
    event = GenderViolenceLeaveEvent(
        days=days,
        days_taken_before=Decimal(90),
        violence_base_pay=InpsSicknessBase(Decimal("1853.17"), Decimal(0)),
    )
    result = regular_period(
        ccnl_id="tessile-smi", level_code="3", year=2026, month=3, events=(event,)
    )
    paid = {
        item.item_id.rsplit("_", 1)[-1]: item.amount
        for item in result.pay_items
        if "_evt0_" in item.item_id
    }
    assert paid == {"abs": Decimal("356.38"), "own": Decimal("356.38")}
    assert result.period_gross == Decimal("2209.55")  # base plus own gross item
    assert (
        result.period_net
        == regular_period(
            ccnl_id="tessile-smi", level_code="3", year=2026, month=3
        ).period_net
    )
