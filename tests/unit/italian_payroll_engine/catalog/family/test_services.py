"""Family filtering and structured errors in the contract catalog."""

from __future__ import annotations

from typing import cast

import pytest

from italian_payroll_engine.agreement.family.loaders import load_family_catalog
from italian_payroll_engine.catalog.family.services import of_family
from italian_payroll_engine.catalog.loaders import list_contracts
from italian_payroll_engine.errors import InvalidInputError


def test_none_preserves_all_contracts_from_an_iterator() -> None:
    """No family filter materializes all contracts in their original order."""
    contracts = list_contracts()[:2]
    assert of_family(iter(contracts), None) == contracts


def test_family_selects_only_matches_in_input_order() -> None:
    """A family filter keeps matching contracts, including repeated entries."""
    by_id = {str(contract.ccnl_id): contract for contract in list_contracts()}
    first = by_id["edilizia-ance"]
    other = by_id["metalmeccanico-federmeccanica"]
    second = by_id["edilizia-artigianato-cna"]
    assert of_family(iter((second, other, first, second)), "edilizia") == (
        second,
        first,
        second,
    )


def test_non_string_family_reports_input_context() -> None:
    """A non-string family is rejected with its field and feature."""
    with pytest.raises(InvalidInputError) as exc:
        of_family((), cast("str", 42))
    assert exc.value.field == "family"
    assert exc.value.feature == "catalog"


def test_unknown_family_reports_input_context_and_choices() -> None:
    """An unknown family is rejected with the catalog's available IDs."""
    known = load_family_catalog().by_id
    expected_remediation = f"Use one of: {', '.join(known)}."
    with pytest.raises(InvalidInputError) as exc:
        of_family((), "not-a-family")
    assert str(exc.value) == (
        "family 'not-a-family' is not a contract family of the catalog"
    )
    assert exc.value.field == "family"
    assert exc.value.feature == "catalog"
    assert exc.value.remediation == expected_remediation
