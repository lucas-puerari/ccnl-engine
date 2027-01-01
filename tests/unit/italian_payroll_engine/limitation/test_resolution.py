"""Closure basis is mandatory exactly when a limitation is resolved."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from italian_payroll_engine.limitation.models import ModelLimitation, NoteLimitation


@pytest.mark.parametrize("model", [NoteLimitation, ModelLimitation])
@pytest.mark.parametrize("basis", ["source", "decision"])
def test_only_resolved_limits_accept_a_basis(
    model: type[NoteLimitation | ModelLimitation], basis: str
) -> None:
    """Both closure bases are accepted, neither on a holding entry."""
    data = _fields(model)
    assert model.model_validate(data).resolved_by is None
    resolved = model.model_validate(data | {"status": "resolved", "resolved_by": basis})
    assert resolved.resolved_by == basis
    with pytest.raises(ValidationError, match="requires resolved_by"):
        model.model_validate(data | {"resolved_by": basis})


@pytest.mark.parametrize("model", [NoteLimitation, ModelLimitation])
def test_resolved_limits_require_a_known_basis(
    model: type[NoteLimitation | ModelLimitation],
) -> None:
    """An omitted or unknown closure basis is not a classification."""
    data = _fields(model) | {"status": "resolved"}
    with pytest.raises(ValidationError, match="requires resolved_by"):
        model.model_validate(data)
    with pytest.raises(ValidationError, match=r"source.*decision"):
        model.model_validate(data | {"resolved_by": "unknown"})


def _fields(model: type[NoteLimitation | ModelLimitation]) -> dict[str, object]:
    fields: dict[str, object] = {"variant": "example", "remediation": "Close it."}
    if model is ModelLimitation:
        fields.update(
            id="example",
            capability="base_salary",
            summary="An example.",
            monetary_impact="no",
            rulesets=["example"],
            source="engine.json",
        )
    return fields
