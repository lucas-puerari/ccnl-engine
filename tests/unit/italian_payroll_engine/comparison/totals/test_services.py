"""Compare a hand-built result with independent provider totals."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import cast

import pytest

from italian_payroll_engine.comparison.totals.items.rules import ProviderItem
from italian_payroll_engine.comparison.totals.models import TotalDifference
from italian_payroll_engine.comparison.totals.services import compare_totals
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from tests.unit.italian_payroll_engine.reconciliation.builders import ResultBuilder


@pytest.mark.parametrize(
    ("reported_net", "difference", "within"),
    [
        ("2000.01", "-0.01", True),
        ("2000.02", "-0.02", True),
        ("2000.03", "-0.03", False),
        ("1999.98", "0.02", True),
        ("1999.97", "0.03", False),
    ],
)
def test_comparison_uses_absolute_gap_but_reports_its_sign(
    reported_net: str, difference: str, *, within: bool
) -> None:
    """For a two-cent inclusive limit, keep signed gaps and the requested order."""
    result = replace(
        ResultBuilder(period_net=Decimal(2000), period_gross=Decimal(3000)).build(),
        issues=(
            CalculationIssue(
                "opening_state_unknown",
                "Earlier payments are not stated.",
                CalculationStatus.INCOMPLETE,
                fact="opening_state",
            ),
        ),
    )
    item = ProviderItem("DUES", "Charge not in the ledger", Decimal(8), "charge")
    comparison = compare_totals(
        result,
        {"net": Decimal(reported_net), "gross": Decimal(3000)},
        tolerance=Decimal("0.02"),
        provider_items=(item,),
    )
    assert comparison.differences == (
        TotalDifference(
            "net", Decimal(2000), Decimal(reported_net), Decimal(difference), within
        ),
        TotalDifference("gross", Decimal(3000), Decimal(3000), Decimal(0), True),
    )
    assert comparison.not_compared == (
        "base_salary",
        "employee_contributions",
        "employer_contributions",
        "tax",
        "tfr",
        "employer_cost",
    )
    assert comparison.tolerance == Decimal("0.02")
    assert comparison.matches is within
    assert not comparison.payable
    (unreconciled,) = comparison.unreconciled
    assert (unreconciled.item, unreconciled.total, unreconciled.reason) == (
        item,
        "net",
        "rule_absent",
    )


@pytest.mark.parametrize(
    ("expected", "tolerance", "field", "words"),
    [
        ({}, "0", "expected", "no total to compare"),
        ({"netto": Decimal(1)}, "0", "expected", "not a total: netto"),
        ({"net": Decimal(1)}, "-0.01", "tolerance", "a finite Decimal >= 0"),
        ({"net": 2000.0}, "0", "expected.net", "a finite Decimal"),
    ],
)
def test_comparison_rejects_invalid_input(
    expected: dict[str, object], tolerance: str, field: str, words: str
) -> None:
    """Reject invalid provider input with the comparison feature and offending path."""
    with pytest.raises(InvalidInputError, match=words) as error:
        compare_totals(
            ResultBuilder().build(),
            cast("dict[str, Decimal]", expected),
            tolerance=Decimal(tolerance),
        )
    assert error.value.field == field
    assert error.value.feature == "compare_totals"
