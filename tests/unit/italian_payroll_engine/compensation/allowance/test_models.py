"""Flags of an allowance that contradict each other are refused."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from italian_payroll_engine.compensation.models import Allowance

_BASE: dict[str, object] = {
    "code": "BOARD",
    "description": "Board of the worker",
    "monthly": {
        "periods": [{"valid_from": "2025-01-01", "valid_until": None, "value": "100"}]
    },
}


def test_only_a_benefit_in_kind_is_part_of_the_global_pay() -> None:
    """A sum paid in cash is already in the pay."""
    with pytest.raises(ValidationError, match="in_global_pay is for a benefit in"):
        Allowance.model_validate(_BASE | {"in_global_pay": True})

    kept = Allowance.model_validate(_BASE | {"in_global_pay": True, "in_kind": True})
    assert kept.in_global_pay


def test_an_allowance_cannot_be_left_out_of_the_contributions() -> None:
    """The INPS base would keep it, so the flag is not supported."""
    with pytest.raises(ValidationError, match="contribution_relevant false is not"):
        Allowance.model_validate(_BASE | {"contribution_relevant": False})


@pytest.mark.parametrize("missing", ["role", "uncommon_role"])
def test_a_group_of_roles_needs_a_role_with_a_notice(missing: str) -> None:
    """The group only keeps the notice of an uncommon role."""
    grouped = {"role": "north", "uncommon_role": True, "role_group": "body"}
    assert Allowance.model_validate(_BASE | grouped).role_group == "body"
    del grouped[missing]
    with pytest.raises(ValidationError, match="role_group needs an uncommon_role"):
        Allowance.model_validate(_BASE | grouped)
