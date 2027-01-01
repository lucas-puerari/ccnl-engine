"""Shared pay-item service safeguards."""

from datetime import date

import pytest

from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.pay_item.policies import PolicyContext, PolicyResolver
from italian_payroll_engine.pay_item.services import _require_resolution


def test_missing_policy_error_identifies_kind_and_date() -> None:
    """A missing rule identifies the requested kind and the policy date."""
    resolver = PolicyResolver([])
    context = PolicyContext(2026, date(2026, 1, 1))
    expected = "No policy rule found for pay-item kind 'unknown' on 2026-01-01"

    with pytest.raises(DataIntegrityError) as error:
        _require_resolution(resolver, "unknown", context)

    assert str(error.value) == expected
