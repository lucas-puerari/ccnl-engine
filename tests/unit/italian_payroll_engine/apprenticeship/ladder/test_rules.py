"""Structured errors for category and group apprenticeship ladders."""

import pytest

from italian_payroll_engine.apprenticeship.ladder.rules import (
    _group_level,
    pay_level,
    track_level,
)
from italian_payroll_engine.apprenticeship.models import (
    ApprenticeshipUnderClassification,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import MissingRequiredFactError, OutOfScopeError


def test_skipped_destination_reports_no_track_for_the_agreement() -> None:
    """The agricultural fifth level is not a destination for an impiegato."""
    ccnl = load_ccnl("cooperative-consorzi-agricoli")
    track = ccnl.apprenticeship_track_named("professionalizzante (livelli 1-5)")
    assert isinstance(track, ApprenticeshipUnderClassification)
    with pytest.raises(OutOfScopeError) as caught:
        pay_level(ccnl, track, ccnl.level_by_code("5"), 1, WorkerCategory.IMPIEGATO)
    error = caught.value
    assert error.reason == "no_track"
    assert error.feature == "apprenticeship"
    assert error.ruleset == "cooperative-consorzi-agricoli"
    assert error.remediation == "Use a destination level of the worker category."


def test_category_dependent_level_reports_the_missing_fact() -> None:
    """Below level 4, skipping level 5 changes the paid level."""
    ccnl = load_ccnl("cooperative-consorzi-agricoli")
    track = ccnl.apprenticeship_track_named("professionalizzante (livelli 1-5)")
    assert isinstance(track, ApprenticeshipUnderClassification)
    with pytest.raises(MissingRequiredFactError) as caught:
        pay_level(ccnl, track, ccnl.level_by_code("4"), 1, None)
    error = caught.value
    assert str(error) == (
        "the apprentice of 'cooperative-consorzi-agricoli' to level '4' "
        "is paid at a level that depends on the worker category: state it"
    )
    assert error.feature == "apprenticeship"
    assert error.ruleset == "cooperative-consorzi-agricoli"
    assert error.remediation == "State the worker category (operaio or impiegato)."


def test_lowest_group_reports_no_track_for_the_agreement() -> None:
    """The chemical agreement has no group below F."""
    ccnl = load_ccnl("chimica-farmaceutica-federchimica")
    track = next(t for t in ccnl.apprenticeship if not t.subsectors)
    assert isinstance(track, ApprenticeshipUnderClassification)
    with pytest.raises(OutOfScopeError) as caught:
        _group_level(ccnl, track, ccnl.level_by_code("F"), 1)
    error = caught.value
    assert error.reason == "no_track"
    assert error.feature == "apprenticeship"
    assert error.ruleset == "chimica-farmaceutica-federchimica"
    assert error.remediation == "Use a destination level above the lowest group."


def test_a_track_with_a_ladder_counts_the_levels_on_it() -> None:
    """Bonifica area B: two steps under B128_clerk on C118, C127, B128_clerk."""
    ccnl = load_ccnl("consorzi-di-bonifica-snebi")
    track = ccnl.apprenticeship_track_named("area_b_executive_b128")
    assert isinstance(track, ApprenticeshipUnderClassification)

    level = track_level(
        ccnl, track, ccnl.level_by_code("B128_clerk"), 2, WorkerCategory.IMPIEGATO
    )

    assert level == ccnl.level_by_code("C118")
