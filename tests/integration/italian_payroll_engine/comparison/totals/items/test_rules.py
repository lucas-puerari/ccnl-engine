"""Boundary and validation rules for provider payslip items."""

from decimal import Decimal

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.comparison.totals.items.rules import (
    ProviderItem,
    unreconciled_items,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
)


def test_amount_at_tolerance_boundary_is_reconciled() -> None:
    """An absolute difference equal to tolerance is still a match."""
    result = PayrollEngine.bundled().calculate_period(period(commercio_l4(), 1))
    amount = abs(result.pay_items[0].amount)
    item = ProviderItem("X", "item", amount + Decimal("0.01"), "fund")
    assert unreconciled_items(result, (item,), Decimal("0.01")) == ()
