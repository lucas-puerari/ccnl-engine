"""Boundary and error metadata for apprenticeship period rules."""

import pytest

from italian_payroll_engine.apprenticeship.period.rules import (
    _find_period_index,
    _scaled,
    period_index,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.errors import MissingRequiredFactError, OutOfScopeError


def test_uncovered_period_error_identifies_reason() -> None:
    """An uncovered month has the machine-readable no-period reason."""
    with pytest.raises(OutOfScopeError) as exc:
        _find_period_index([], 3)
    assert exc.value.reason == "no_period"


def test_uncovered_period_error_identifies_feature() -> None:
    """An uncovered month is attributed to the apprenticeship feature."""
    with pytest.raises(OutOfScopeError) as exc:
        _find_period_index([], 3)
    assert exc.value.feature == "apprenticeship"


def test_uncovered_period_error_explains_month() -> None:
    """The error reports the elapsed month that could not be located."""
    with pytest.raises(OutOfScopeError) as exc:
        _find_period_index([], 3)
    assert str(exc.value) == "no apprenticeship period covers months_elapsed=3"


def test_uncovered_period_error_suggests_checking_range() -> None:
    """The remediation tells the caller to check the track's covered range."""
    with pytest.raises(OutOfScopeError) as exc:
        _find_period_index([], 3)
    assert exc.value.remediation == (
        "Verify that months_elapsed is within the range covered by the track."
    )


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
