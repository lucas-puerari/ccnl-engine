"""Selection errors retain the context needed to correct the input."""

from __future__ import annotations

import pytest

from italian_payroll_engine.apprenticeship.selection.rules import select_track
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRequiredFactError, OutOfScopeError
from italian_payroll_engine.inputs import Apprentice
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)


def test_destination_outside_unsourced_list_has_no_track() -> None:
    """A destination not admitted by the article has the no-track reason."""
    ccnl = load_ccnl("farmacie-municipalizzate-assofarm")
    with pytest.raises(OutOfScopeError) as caught:
        select_track(ccnl, ccnl.level_by_code("5"), Apprentice(0))
    assert caught.value.reason == "no_track"


def test_unsourced_destination_reports_source_and_missing_data() -> None:
    """The refusal names the source and what the caller needs to acquire."""
    missing = (
        "the entry, intermediate and exit levels of an apprentice to the Secondo "
        "and Terzo livello: Annex F prints them only for the Farmacista Collaboratore "
        "(Primo) and the Quarto livello posts"
    )
    ccnl = load_ccnl("farmacie-municipalizzate-assofarm")
    with pytest.raises(OutOfScopeError) as caught:
        select_track(ccnl, ccnl.level_by_code("2"), Apprentice(0))
    assert str(caught.value) == (
        "CCNL 'farmacie-municipalizzate-assofarm' admits destination level "
        "'2' (Art. 7 c. 4; Allegato F (p. 46)), but its apprenticeship pay is not "
        f"sourced: {missing}"
    )
    assert caught.value.remediation == f"Acquire the missing data: {missing}"
    assert caught.value.reason == "schedule_not_sourced"
    assert caught.value.feature == "apprenticeship"
    assert caught.value.ruleset == "farmacie-municipalizzate-assofarm"


def test_unsourced_destination_without_location_is_refused() -> None:
    """An unsourced entry can have missing provenance without a location."""
    ccnl = load_ccnl("farmacie-municipalizzate-assofarm")
    entry = ccnl.parameters.apprenticeship_unsourced[0]
    entry = entry.model_copy(
        update={"provenance": RuleProvenance(status=ProvenanceStatus.MISSING)}
    )
    parameters = ccnl.parameters.model_copy(
        update={"apprenticeship_unsourced": (entry,)}
    )
    ccnl = ccnl.model_copy(update={"parameters": parameters})
    with pytest.raises(OutOfScopeError) as caught:
        select_track(ccnl, ccnl.level_by_code("2"), Apprentice(0))
    assert str(caught.value).startswith(
        "CCNL 'farmacie-municipalizzate-assofarm' admits destination level "
        "'2', but its apprenticeship pay is not sourced: "
    )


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
    assert error.feature == "apprenticeship"
    assert error.ruleset == "edilizia-pmi-confapi-aniem"
    assert "['first', 'second']" in str(error)
    assert error.remediation == "Set Apprentice.track to one of: ['first', 'second']."


@pytest.mark.parametrize(
    ("ruleset", "level", "fact", "remediation"),
    [
        pytest.param(
            "edilizia-artigianato-cna",
            "3",
            "worker category",
            "State the worker category (operaio or impiegato).",
            id="category",
        ),
        pytest.param(
            "calzaturiero-assocalzaturifici",
            "4",
            "Apprentice.objective_one_area",
            "State Apprentice.objective_one_area.",
            id="area",
        ),
    ],
)
def test_missing_track_fact_reports_contract_and_remediation(
    ruleset: str, level: str, fact: str, remediation: str
) -> None:
    """An incomplete track choice identifies the contract and fact to supply."""
    ccnl = load_ccnl(ruleset)
    with pytest.raises(MissingRequiredFactError) as caught:
        select_track(ccnl, ccnl.level_by_code(level), Apprentice(0))
    assert fact in str(caught.value)
    assert caught.value.feature == "apprenticeship"
    assert caught.value.ruleset == ruleset
    assert caught.value.remediation == remediation


@pytest.mark.parametrize(
    ("inside", "expected"),
    [(True, "prof_L2_L5_obiettivo_1"), (False, "prof_L2_L5")],
)
def test_unnamed_track_selection_uses_workplace_area(
    inside: bool, expected: str
) -> None:
    """Article 23 assigns the Objective 1 schedule only within those areas."""
    ccnl = load_ccnl("calzaturiero-assocalzaturifici")
    apprentice = Apprentice(0, objective_one_area=inside)

    track = select_track(ccnl, ccnl.level_by_code("4"), apprentice)

    assert track.name == expected
