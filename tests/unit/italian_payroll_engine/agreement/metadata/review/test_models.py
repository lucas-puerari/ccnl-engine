"""A divergence is closed by a decision that can be tested."""

from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.metadata.review.models import (
    Divergence,
    DivergenceDecision,
)

_REVIEW_BY = date(2027, 6, 30)


def _divergence(decision: DivergenceDecision, **fields: object) -> Divergence:
    return Divergence.model_validate({
        "subject": "net 1 against 2",
        "decision": decision,
        "cause": "a rounding",
        "evidence": "a test",
        **fields,
    })


def _refusal(decision: DivergenceDecision, **fields: object) -> str:
    with pytest.raises(ValidationError) as caught:
        _divergence(decision, **fields)
    (error,) = caught.value.errors()
    assert error["type"] == "value_error"
    return error["msg"]


def test_a_missing_source_names_the_limitation_that_blocks_the_runs() -> None:
    """And only that decision does."""
    missing = DivergenceDecision.SOURCE_CONTEXT_MISSING

    assert _divergence(missing, limitation="a_variant").limitation == "a_variant"
    assert "names its limitation" in _refusal(missing)
    assert "names its limitation" in _refusal(
        DivergenceDecision.ACCEPTED_EXTERNAL_VARIANCE,
        review_by=_REVIEW_BY,
        limitation="a_variant",
    )


def test_an_accepted_variance_states_when_it_is_looked_at_again() -> None:
    """And only that decision does."""
    accepted = DivergenceDecision.ACCEPTED_EXTERNAL_VARIANCE

    assert _divergence(accepted, review_by=_REVIEW_BY).review_by == _REVIEW_BY
    assert "has a review_by" in _refusal(accepted)
    assert "has a review_by" in _refusal(
        DivergenceDecision.SOURCE_CONTEXT_MISSING,
        limitation="a_variant",
        review_by=_REVIEW_BY,
    )
