"""Errors for an unspecified apprenticeship workplace area."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.apprenticeship.area.rules import of_area
from italian_payroll_engine.apprenticeship.models import (
    ApprenticeshipPercentage,
    ApprenticeshipPeriod,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.inputs import Apprentice

if TYPE_CHECKING:
    from italian_payroll_engine.apprenticeship.models import ApprenticeshipTrack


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


@pytest.mark.parametrize("inside", [True, False])
def test_the_stated_area_keeps_its_own_tracks(inside: bool) -> None:
    """The Objective 1 track in the areas, the other one elsewhere."""
    ccnl = load_ccnl("calzaturiero-assocalzaturifici")
    periods = (
        ApprenticeshipPeriod(
            months_from=0, months_until=None, percentage=Decimal("0.70")
        ),
    )
    tracks: list[ApprenticeshipTrack] = [
        ApprenticeshipPercentage(
            name=name,
            destination_levels=("4",),
            periods=periods,
            objective_one=objective,
        )
        for name, objective in (("south", True), ("rest", False))
    ]

    kept = of_area(ccnl, tracks, Apprentice(0, objective_one_area=inside))

    assert [t.name for t in kept] == ["south" if inside else "rest"]
