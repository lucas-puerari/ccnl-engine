"""Gross pay of a run's pay chain."""

from decimal import Decimal

from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.period.context.services import chain_gross


def test_chain_gross_adds_seniority_to_base() -> None:
    """With no allowances, 1000.00 base plus 25.50 seniority gives 1025.50."""
    chain = MonthlyPayChain(
        base=Decimal("1000.00"), seniority=Decimal("25.50"), allowances=()
    )

    assert chain_gross(chain) == Decimal("1025.50")
