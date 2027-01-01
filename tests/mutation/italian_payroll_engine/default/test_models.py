"""A classification of a default states its reason and its targets."""

from __future__ import annotations

import pytest

from italian_payroll_engine.default.models import DefaultPolicy, FieldDefault


def test_targets_on_a_default_that_states_the_fact_are_refused() -> None:
    """The message says when capability, fact and enforcement are set."""
    with pytest.raises(ValueError, match="requires_fact") as refused:
        FieldDefault(DefaultPolicy.ABSENCE_IS_FACT, "none", capability="surtax")

    assert str(refused.value) == (
        f"{DefaultPolicy.ABSENCE_IS_FACT} default: a reason is required, and "
        "capability, fact and enforcement are set exactly for requires_fact; got "
        "('surtax', None, None)"
    )
