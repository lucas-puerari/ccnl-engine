"""Notice indemnity tax on a household payroll."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.termination.notice.settlement.services import (
    NoticeTax,
    notice_tax,
)

if TYPE_CHECKING:
    from italian_payroll_engine.pay_item.facade import PayItem
    from italian_payroll_engine.period.context.services import RunContext


def test_household_records_the_indemnity_without_withholding() -> None:
    """No indemnity posts nothing; 300 less 30 leaves 270 to declare."""
    ctx = cast("RunContext", SimpleNamespace(withholding_agent=False, fiscal_year=2026))
    item = cast(
        "PayItem", SimpleNamespace(kind="notice_indemnity_item", amount=Decimal(300))
    )
    assert notice_tax(ctx, (), Decimal(0), None) == NoticeTax()
    result = notice_tax(ctx, (item,), Decimal(30), None)
    assert not result.entries
    assert not result.issues
    (decision,) = result.decisions
    assert decision.amount == 0
    assert decision.reason_code == "not_withholding_agent"
    assert decision.inputs == {
        "indemnity": Decimal(300),
        "employee_inps": Decimal(30),
        "taxable": Decimal(270),
    }
