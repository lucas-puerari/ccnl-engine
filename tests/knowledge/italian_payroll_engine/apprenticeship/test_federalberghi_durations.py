"""Professionalising apprenticeship maximums from the 2012 accord and 2014 renewal."""

import pytest

from italian_payroll_engine.apprenticeship.models import ApprenticeshipPercentage
from italian_payroll_engine.apprenticeship.selection.rules import select_track
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import Apprentice


@pytest.mark.parametrize(
    "slug",
    ["turismo-federalberghi", "turismo-federalberghi-alberghi-minori"],
)
def test_level_six_base_and_conditional_maxima(slug: str) -> None:
    """The selected track exposes the sourced 24- versus 22-month maximum."""
    ccnl = load_ccnl(slug)
    level = ccnl.level_by_code("6")
    base = select_track(ccnl, level, Apprentice(months_elapsed=0))
    reduced = select_track(
        ccnl,
        level,
        Apprentice(months_elapsed=0, track="professionalizzante_14bis_6"),
    )
    assert isinstance(base, ApprenticeshipPercentage)
    assert isinstance(reduced, ApprenticeshipPercentage)
    assert base.maximum_months == 24
    assert reduced.maximum_months == 22
    assert reduced.description is not None
    assert reduced.provenance is not None
    assert reduced.provenance.location is not None
    assert "at least one" in reduced.description
    assert "formal" in reduced.description
    assert "non-formal" in reduced.description
    assert "informal" in reduced.description
    assert reduced.provenance.location.page == "12"
    assert reduced.provenance.location.quote is not None
    assert "6  22  30" in reduced.provenance.location.quote
    assert reduced.provenance.location.source_document.sha256 == (
        "c81ff0334a9dbed9ec45136ced81d7e1db51a3d0f082badf511969a1fd049356"
    )


@pytest.mark.parametrize(
    "slug",
    ["turismo-federalberghi", "turismo-federalberghi-alberghi-minori"],
)
def test_every_level_and_artisan_profile_has_distinct_maximum(slug: str) -> None:
    """Keep the ordinary and Annex 4 profile durations distinct at every level."""
    ccnl = load_ccnl(slug)
    for level, base, reduced in [
        ("2", 36, 34),
        ("3", 36, 34),
        ("4", 36, 34),
        ("5", 36, 34),
        ("6s", 36, 34),
        ("6", 24, 22),
    ]:
        destination = ccnl.level_by_code(level)
        default = select_track(ccnl, destination, Apprentice(months_elapsed=0))
        named = next(
            track
            for track in ccnl.apprenticeship
            if track.name.startswith("professionalizzante_14bis_")
            and "artigiano" not in track.name
            and level in track.destination_levels
        )
        assert isinstance(default, ApprenticeshipPercentage)
        assert isinstance(named, ApprenticeshipPercentage)
        assert default.maximum_months == base
        assert named.maximum_months == reduced
    for level, base, reduced in [("2", 48, 46), ("3", 48, 46), ("4", 42, 40)]:
        destination = ccnl.level_by_code(level)
        for name, maximum in [
            (f"artigiano_{level}", base),
            (f"professionalizzante_14bis_artigiano_{level}", reduced),
        ]:
            track = select_track(
                ccnl, destination, Apprentice(months_elapsed=0, track=name)
            )
            assert isinstance(track, ApprenticeshipPercentage)
            assert track.maximum_months == maximum
            assert track.description is not None
            assert "only" in track.description
