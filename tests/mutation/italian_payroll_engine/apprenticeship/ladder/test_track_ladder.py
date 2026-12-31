"""The ladder a track states in place of the order of the levels."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.models import CCNL
from italian_payroll_engine.apprenticeship.ladder.rules import ladder_level
from italian_payroll_engine.apprenticeship.models import (
    ApprenticeshipUnderClassification,
)
from italian_payroll_engine.catalog.loaders import load_ccnl

_CCNL = load_ccnl("chimica-farmaceutica-federchimica")
_FOUND = next(
    t for t in _CCNL.apprenticeship if t.name == "professionalizzante_lubrificanti"
)
assert isinstance(_FOUND, ApprenticeshipUnderClassification)
_TRACK: ApprenticeshipUnderClassification = _FOUND


@pytest.mark.parametrize(
    ("destination", "below", "level"),
    [("F", 0, "F"), ("F", 1, "G"), ("H", 1, "I"), ("Q1", 2, "A")],
)
def test_the_level_below_on_the_ladder(
    destination: str, below: int, level: str
) -> None:
    """The F of the sector is above the G, and the I is the lowest."""
    assert ladder_level(_TRACK, destination, below) == level


@pytest.mark.parametrize(("destination", "below"), [("I", 1), ("H", 2), ("D1", 0)])
def test_a_level_the_ladder_lacks(destination: str, below: int) -> None:
    """Below the lowest, or of another sector."""
    with pytest.raises(ValueError) as caught:  # noqa: PT011
        ladder_level(_TRACK, destination, below)

    assert str(caught.value) == (
        f"no level {below} below {destination!r} on the ladder "
        "['I', 'H', 'G', 'F', 'E', 'D', 'C', 'B', 'A', 'Q2', 'Q1']"
    )


@pytest.mark.parametrize(
    ("ladder", "why"),
    [
        (("G", "F", "E", "D", "C", "B", "A", "Q2", "Q1"), "no level 2 below 'G'"),
        (("I", "Z", "G", "F", "E", "D", "C", "B", "A", "Q2", "Q1"), "Z"),
    ],
    ids=["too-short", "unknown-level"],
)
def test_a_ladder_the_agreement_refuses(ladder: tuple[str, ...], why: str) -> None:
    """Every destination has the levels its periods pay."""
    wrong = _TRACK.model_copy(update={"ladder": ladder})
    fields = {**_CCNL.model_dump(), "apprenticeship": (wrong.model_dump(),)}

    with pytest.raises(ValidationError, match=why):
        CCNL.model_validate(fields)
