"""Structured errors for a contract-stated apprenticeship level."""

from __future__ import annotations

import pytest

from italian_payroll_engine.apprenticeship.models import (
    ApprenticeshipUnderClassification,
    UnderClassificationPeriod,
)
from italian_payroll_engine.apprenticeship.stated.rules import levels_below
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.errors import InvalidInputError


def test_missing_stated_level_identifies_the_base_salary_input() -> None:
    """The rejection identifies the missing input and the calculation it affects."""
    track = ApprenticeshipUnderClassification(
        name="stated",
        destination_levels=("E",),
        periods=(
            UnderClassificationPeriod(months_from=0, months_until=None, levels_below=2),
        ),
        stated_by_contract=True,
    )
    with pytest.raises(InvalidInputError) as error:
        levels_below(track, 0, Apprentice(months_elapsed=1))
    assert error.value.field == "Apprentice.levels_below"
    assert error.value.feature == "base_salary"
