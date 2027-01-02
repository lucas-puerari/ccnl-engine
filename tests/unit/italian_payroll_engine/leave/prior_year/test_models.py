"""The limits of the clause of the ferie allowance."""

from __future__ import annotations

from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.leave.prior_year.models import PriorYearFerieAllowance

_CLAUSE = {
    "divisor": "312",
    "valid_from": "2027-01-01",
    "provenance": {"status": "assumed"},
}


def test_a_clause_without_a_threshold_pays_from_the_first_cent() -> None:
    """The minimum is zero when the text has none."""
    clause = PriorYearFerieAllowance.model_validate(_CLAUSE)
    assert clause.minimum == Decimal(0)
    assert clause.divisor == Decimal(312)


@pytest.mark.parametrize(
    "wrong", [{"divisor": "0"}, {"minimum": "-0.01"}, {"extra": "1"}]
)
def test_a_wrong_clause_is_refused(wrong: dict[str, str]) -> None:
    """No zero divisor, negative threshold or unknown field."""
    with pytest.raises(ValidationError):
        PriorYearFerieAllowance.model_validate(_CLAUSE | wrong)


@pytest.mark.parametrize("valid", [{"divisor": "0.5"}, {"minimum": "0"}])
def test_the_limits_are_accepted(valid: dict[str, str]) -> None:
    """A divisor above zero and a threshold of zero are clauses."""
    PriorYearFerieAllowance.model_validate(_CLAUSE | valid)


def test_a_clause_cannot_change() -> None:
    """The rules of a bundle are shared between runs."""
    clause = PriorYearFerieAllowance.model_validate(_CLAUSE)
    with pytest.raises(ValidationError):
        clause.divisor = Decimal(1)  # type: ignore[misc]
