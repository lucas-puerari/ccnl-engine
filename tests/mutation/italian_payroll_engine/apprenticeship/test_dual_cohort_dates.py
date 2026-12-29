"""Dated dual cohorts: named tracks and the signing-day boundary."""

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.apprenticeship.cohort.rules import dual_cohort
from italian_payroll_engine.apprenticeship.dual.rules import _track
from italian_payroll_engine.apprenticeship.models import (
    ApprenticeshipPercentage,
    ApprenticeshipPeriod,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.apprentice.inputs import ApprenticeshipProgramme
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.errors import InvalidInputError, MissingRequiredFactError

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.models import Level

_CHANGE = date(2026, 12, 4)
_FIRST = ApprenticeshipProgramme.FIRST_LEVEL


def _choose(apprentice: Apprentice, hired: date | None, level: str = "5") -> Apprentice:
    """Apply a generic dated percentage track to a level and cohort.

    Returns:
        The apprentice selected for the cohort.
    """
    track = ApprenticeshipPercentage(
        name="old",
        destination_levels=("5",),
        periods=(
            ApprenticeshipPeriod(
                months_from=0, months_until=None, percentage=Decimal("0.45")
            ),
        ),
        programme=_FIRST,
        signed_before=_CHANGE,
    )
    contract = SimpleNamespace(
        apprenticeship=(track,), meta=SimpleNamespace(ccnl_id="example")
    )
    chosen = cast("Level", SimpleNamespace(code=level))
    return dual_cohort(cast("CCNL", contract), chosen, apprentice, hired)


def test_a_level_without_an_old_track_asks_for_nothing() -> None:
    """No old track for level 4: not even the start date is needed."""
    ordinary = Apprentice(0, programme=_FIRST)
    assert _choose(ordinary, None, level="4") is ordinary


def test_day_before_selects_old_track_and_day_of_change_does_not() -> None:
    """The signed-before cut is exclusive on the signing day."""
    ordinary = Apprentice(0, programme=_FIRST)
    assert _choose(ordinary, date(2026, 12, 3)).track == "old"
    assert _choose(ordinary, _CHANGE).track is None


def test_explicit_tracks_cannot_cross_the_change() -> None:
    """An explicit new track before the date or an old one on it fails."""
    with pytest.raises(InvalidInputError):
        _choose(Apprentice(0, programme=_FIRST, track="new"), date(2026, 12, 3))
    with pytest.raises(InvalidInputError):
        _choose(Apprentice(0, programme=_FIRST, track="old"), _CHANGE)
    assert (
        _choose(Apprentice(0, programme=_FIRST, track="old"), date(2026, 12, 3)).track
        == "old"
    )
    assert _choose(Apprentice(0, programme=_FIRST, track="new"), _CHANGE).track == "new"


def test_named_only_track_is_not_chosen_by_default() -> None:
    """The short third-level placement must be explicitly named."""
    ccnl = load_ccnl("studi-professionali-confprofessioni")
    level = ccnl.level_by_code("2")
    ordinary = Apprentice(8, programme=ApprenticeshipProgramme.THIRD_LEVEL)
    assert _track(ccnl, level, ordinary).name != "praticantato_breve_2026"
    named = Apprentice(
        8,
        programme=ApprenticeshipProgramme.THIRD_LEVEL,
        track="praticantato_breve_2026",
    )
    assert _track(ccnl, level, named).name == "praticantato_breve_2026"


def test_unknown_start_and_other_programme() -> None:
    """Only a matching programme requires the dated signing fact."""
    with pytest.raises(MissingRequiredFactError):
        _choose(Apprentice(0, programme=_FIRST), None)
    other = Apprentice(0, programme=ApprenticeshipProgramme.PROFESSIONALISING)
    assert _choose(other, None) is other
