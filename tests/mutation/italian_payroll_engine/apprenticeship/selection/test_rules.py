"""Selection errors retain the context needed to correct the input."""

from __future__ import annotations

import pytest

from italian_payroll_engine.apprenticeship.selection.rules import select_track
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRequiredFactError, OutOfScopeError
from italian_payroll_engine.inputs import Apprentice


def test_track_without_named_only_is_selected_by_default() -> None:
    """A track without the optional named-only flag remains eligible."""
    ccnl = load_ccnl("edilizia-pmi-confapi-aniem")
    track = ccnl.apprenticeship_track_named("gruppo_4_operai").model_copy(
        update={"categories": ()}
    )
    track.__dict__.pop("named_only")  # Simulate a track without the field.
    ccnl = ccnl.model_copy(update={"apprenticeship": (track,)})

    assert select_track(ccnl, ccnl.level_by_code("2"), Apprentice(0)) is track


def test_named_track_for_wrong_destination_reports_context() -> None:
    """A named track cannot be used for a destination it does not cover."""
    ccnl = load_ccnl("edilizia-pmi-confapi-aniem")
    track = ccnl.apprenticeship_track_named("gruppo_3_operai")
    level = ccnl.level_by_code("2").model_copy(update={"code": "outside"})
    with pytest.raises(OutOfScopeError) as caught:
        select_track(ccnl, level, Apprentice(0, track=track.name))
    error = caught.value
    assert error.reason == "no_track"
    assert error.feature == "apprenticeship"
    assert error.ruleset == "edilizia-pmi-confapi-aniem"
    assert (
        error.remediation
        == "Choose a track whose destination_levels includes 'outside'."
    )
    assert "does not cover destination level 'outside'" in str(error)


def test_uncovered_destination_reports_eligible_levels() -> None:
    """An uncovered destination reports the union of the available levels."""
    ccnl = load_ccnl("edilizia-pmi-confapi-aniem")
    track = ccnl.apprenticeship_track_named("gruppo_3_operai").model_copy(
        update={"destination_levels": ("2", "1")}
    )
    ccnl = ccnl.model_copy(update={"apprenticeship": (track,)})
    level = ccnl.level_by_code("2").model_copy(update={"code": "outside"})
    with pytest.raises(OutOfScopeError) as caught:
        select_track(ccnl, level, Apprentice(0))
    error = caught.value
    assert error.reason == "no_track"
    assert error.feature == "apprenticeship"
    assert error.ruleset == "edilizia-pmi-confapi-aniem"
    assert "eligible destination levels: ['1', '2']" in str(error)
    assert error.remediation == (
        "Use a level code listed in eligible_destination_levels, "
        "or use a standard (non-apprenticeship) contract type."
    )


def test_ambiguous_tracks_report_choices() -> None:
    """Two unnamed tracks require the caller to choose a track by name."""
    ccnl = load_ccnl("edilizia-pmi-confapi-aniem")
    track = ccnl.apprenticeship_track_named("gruppo_3_operai")
    first = track.model_copy(
        update={"name": "first", "named_only": False, "categories": ()}
    )
    second = track.model_copy(
        update={"name": "second", "named_only": False, "categories": ()}
    )
    ccnl = ccnl.model_copy(update={"apprenticeship": (first, second)})
    with pytest.raises(OutOfScopeError) as caught:
        select_track(ccnl, ccnl.level_by_code("2"), Apprentice(0))
    error = caught.value
    assert error.reason == "ambiguous_track"
    assert error.ruleset == "edilizia-pmi-confapi-aniem"
    assert "['first', 'second']" in str(error)
    assert error.remediation == "Set Apprentice.track to one of: ['first', 'second']."


def test_missing_category_reports_apprenticeship_feature() -> None:
    """A category-dependent choice identifies the affected feature."""
    ccnl = load_ccnl("edilizia-artigianato-cna")
    with pytest.raises(MissingRequiredFactError) as caught:
        select_track(ccnl, ccnl.level_by_code("3"), Apprentice(0))
    assert caught.value.feature == "apprenticeship"
    assert (
        caught.value.remediation == "State the worker category (operaio or impiegato)."
    )
