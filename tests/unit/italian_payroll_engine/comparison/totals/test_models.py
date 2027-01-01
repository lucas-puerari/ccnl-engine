"""Reading comparison totals from pay items and ledger accounts."""

from decimal import Decimal

from italian_payroll_engine.comparison.totals.models import (
    TotalDifference,
    TotalsComparison,
)


def _comparison(*within: bool) -> TotalsComparison:
    differences = tuple(
        TotalDifference("tax", Decimal(100), Decimal(100), Decimal(0), flag)
        for flag in within
    )
    return TotalsComparison(differences, ("base_salary",), Decimal("0.01"), False)


def test_one_total_outside_the_tolerance_is_not_a_match() -> None:
    """A total within the tolerance does not make up for one outside."""
    assert _comparison(True, False).matches is False


def test_totals_within_the_tolerance_match_whatever_else() -> None:
    """A total not compared and a result not payable do not change it."""
    assert _comparison(True, True).matches is True
