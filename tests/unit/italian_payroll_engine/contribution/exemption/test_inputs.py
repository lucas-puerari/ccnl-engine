"""Input validation for contribution exemptions."""

from __future__ import annotations

import pytest

from italian_payroll_engine import InvalidInputError
from italian_payroll_engine.contribution.exemption.inputs import MothersExemption


def test_the_birth_day_must_be_a_date() -> None:
    """A string is rejected."""
    with pytest.raises(InvalidInputError, match="youngest_child_born_on"):
        MothersExemption("2015-04-02")  # type: ignore[arg-type]
