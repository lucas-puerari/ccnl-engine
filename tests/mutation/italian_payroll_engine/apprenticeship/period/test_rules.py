"""Boundary and error metadata for apprenticeship period rules."""

from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.apprenticeship.period.rules import _scaled, period_index
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.errors import MissingRequiredFactError

if TYPE_CHECKING:
    from italian_payroll_engine.apprenticeship.models import ApprenticeshipTrack


def test_scaled_month_is_floored() -> None:
    """One of five months on a three-month track is month zero."""
    ccnl = load_ccnl("multiservizi-anip")
    (track,) = ccnl.apprenticeship_tracks_for("5")
    assert _scaled(track, 1, 3, 5) == 0


def test_scaled_midpoint_month_is_floored() -> None:
    """The last reached month is floor((2 * 3 - 1) / 4) = 1."""
    ccnl = load_ccnl("multiservizi-anip")
    (track,) = ccnl.apprenticeship_tracks_for("5")
    track = track.model_copy(update={"midpoint_month_second": True})
    assert _scaled(track, 1, 3, 4) == 1


def test_half_track_without_midpoint_flag_places_odd_midpoint_first() -> None:
    """Without the optional flag, month 3 of a seven-month programme is first."""
    ccnl = load_ccnl("ortofrutticoli-agrumari")
    track = ccnl.apprenticeship_track_named("professionalizzante_meta")
    legacy_track = cast("ApprenticeshipTrack", SimpleNamespace(periods=track.periods))
    apprentice = Apprentice(months_elapsed=3, programme_months=7)

    assert period_index(ccnl, legacy_track, apprentice) == 0


def test_missing_programme_error_identifies_ruleset() -> None:
    """The missing fact is scoped to the agreement being evaluated."""
    ccnl = load_ccnl("ortofrutticoli-agrumari")
    track = ccnl.apprenticeship_track_named("professionalizzante_meta")
    with pytest.raises(MissingRequiredFactError) as exc:
        period_index(ccnl, track, Apprentice(months_elapsed=3))
    assert exc.value.ruleset == "ortofrutticoli-agrumari"


def test_missing_programme_error_identifies_feature() -> None:
    """The structured feature identifies the apprenticeship computation."""
    ccnl = load_ccnl("ortofrutticoli-agrumari")
    track = ccnl.apprenticeship_track_named("professionalizzante_meta")
    with pytest.raises(MissingRequiredFactError) as exc:
        period_index(ccnl, track, Apprentice(months_elapsed=3))
    assert exc.value.feature == "apprenticeship"


def test_missing_programme_error_suggests_the_missing_fact() -> None:
    """The structured remediation tells the caller which fact to state."""
    ccnl = load_ccnl("ortofrutticoli-agrumari")
    track = ccnl.apprenticeship_track_named("professionalizzante_meta")
    with pytest.raises(MissingRequiredFactError) as exc:
        period_index(ccnl, track, Apprentice(months_elapsed=3))
    assert exc.value.remediation == "State Apprentice.programme_months."
