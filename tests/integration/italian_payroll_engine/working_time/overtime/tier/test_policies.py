"""Notice of the 50% past two Saturday hours, repair and maintenance excepted."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.event.facade import (
    OvertimeEvent,
    OvertimeKind,
)
from tests.integration.italian_payroll_engine.variable_pay.travel.test_handlers import (
    _run,
)

_EVENT = OvertimeEvent(
    date(2026, 3, 7), Decimal(3), Decimal(10), kind=OvertimeKind.SATURDAY
)


def test_the_notice_does_not_block_the_run() -> None:
    """3 h x 10: 2 x 12.50 + 15.00 = 40.00, the overtime not blocked."""
    result = _run(_EVENT)
    (paid,) = [i.amount for i in result.pay_items if i.kind == "overtime_earning"]
    assert paid == Decimal("40.00")
    assert [i.code for i in result.issues if i.capability == "overtime"] == [
        "overtime_tier_exception_not_checked"
    ]
    assert "overtime_tier_exception_not_checked" not in {
        b.detail for b in result.blockers
    }
