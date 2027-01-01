"""Direct checks of prorated maternity variable pay and rounded top-ups."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.inputs import MaternityVariablePay
from italian_payroll_engine.absence.insured.maternity.variable.rules import (
    top_up,
    variable_target,
)
from italian_payroll_engine.catalog.loaders import load_ccnl


@pytest.mark.parametrize(
    ("mode", "units", "amount"),
    [
        ("included", 3, "37.545"),
        ("included", 0, "0"),
        ("empty", 3, "0"),
        ("missing", 3, "0"),
    ],
)
def test_variable_target_is_unrounded_and_uses_only_included_kinds(
    mode: str, units: int, amount: str
) -> None:
    """Three tenths of 100.05 and 25.10 is 37.545 without the other 600."""
    work = load_ccnl("commercio-confcommercio").work_rules
    assert work is not None
    assert work.insured_absence is not None
    clause = work.insured_absence.maternity
    assert clause is not None
    rules = (
        None
        if mode == "missing"
        else clause.model_copy(
            update={
                "included_variable_kinds": ("unit_productivity", "work_performed")
                if mode == "included"
                else ()
            }
        )
    )
    variables = (
        MaternityVariablePay("unit_productivity", Decimal("100.05")),
        MaternityVariablePay("individual_or_group_targets", Decimal(600)),
        MaternityVariablePay("work_performed", Decimal("25.10")),
    )
    assert variable_target(variables, rules, Decimal(units), Decimal(10)) == Decimal(
        amount
    )


@pytest.mark.parametrize(
    ("gap", "covered", "days", "amount"),
    [
        ("100.05", 1, 2, "50.03"),
        ("-30", 1, 2, "0"),
        ("0", 1, 2, "0"),
        ("100", 0, 0, "0"),
    ],
)
def test_only_the_positive_covered_gap_is_rounded(
    gap: str, covered: int, days: int, amount: str
) -> None:
    """Half of 100.05 is 50.025 and posts 50.03."""
    assert top_up(Decimal(gap), covered, days) == Decimal(amount)
