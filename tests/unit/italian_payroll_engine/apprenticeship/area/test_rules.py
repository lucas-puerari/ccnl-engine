"""Errors for an unspecified apprenticeship workplace area."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.apprenticeship.area.rules import of_area
from italian_payroll_engine.apprenticeship.models import (
    ApprenticeshipPercentage,
    ApprenticeshipPeriod,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.inputs import Apprentice


def _missing_area_error() -> MissingRequiredFactError:
    """Raise the error for an Objective 1 track without a stated area.

    Returns:
        The captured missing fact error.
    """
    ccnl = load_ccnl("calzaturiero-assocalzaturifici")
    track = ApprenticeshipPercentage(
        name="objective_one",
        destination_levels=("4",),
        periods=(
            ApprenticeshipPeriod(
                months_from=0, months_until=None, percentage=Decimal("0.70")
            ),
        ),
        objective_one=True,
    )
    with pytest.raises(MissingRequiredFactError) as caught:
        of_area(ccnl, [track], Apprentice(0))
    return caught.value


def test_the_missing_area_error_names_the_feature_and_the_input() -> None:
    """The structured error identifies the feature and the fact to state."""
    error = _missing_area_error()
    assert error.feature == "apprenticeship"
    assert error.remediation == "State Apprentice.objective_one_area."
