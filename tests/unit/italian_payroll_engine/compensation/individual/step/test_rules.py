"""Relative absorption of individual pay against a reference level."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.individual.step.rules import relative_reduction
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource


@pytest.mark.parametrize(
    ("month", "months", "expected"),
    [(2, None, "0"), (3, None, "2.07"), (3, 0, "2.07"), (3, 48, "55.83")],
)
def test_relative_reduction_uses_minimum_and_bare_step_differences(
    month: int, months: int | None, expected: str
) -> None:
    """The level minima differ by EUR 2.07 more and a new bare step by 53.76."""
    ccnl = load_ccnl("bancari-abi")
    clause = ccnl.parameters.relative_individual_absorption
    assert clause is not None
    day = date(2026, month, 1)
    fact = (
        None if months is None else SeniorityFact(months, day, SenioritySource.PAYSLIP)
    )
    assert relative_reduction(ccnl, clause, fact, date(2026, 2, 1), day) == Decimal(
        expected
    )
