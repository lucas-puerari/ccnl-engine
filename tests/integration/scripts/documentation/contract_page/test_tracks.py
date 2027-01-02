"""The names of the apprenticeship tracks on the contract pages."""

from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path
from typing import Any

import pytest

from scripts.documentation.contract_page.apprentice import apprentice_lines
from scripts.documentation.contract_page.tracks import track_names, words_of

_AGREEMENTS = sorted(
    Path(__file__)
    .resolve()
    .parents[5]
    .glob("src/italian_payroll_engine/knowledge/agreement/*.json")
)


@pytest.mark.parametrize(
    ("name", "levels", "words", "length"),
    [
        ("professionalizzante", "3", "", ""),
        ("professionalizzante - dest livello 3", "3", "", ""),
        ("professionalizzante (livelli 1-5)", "1 2 3 4 5", "", ""),
        ("destinazione 7", "7", "", ""),
        ("prof_L6_L8", "6 7 8", "", ""),
        ("professionalizzante_2", "4", "", ""),
        ("30m-75-85-90", "3", "", "30 mesi"),
        ("professionalizzante_24_mesi", "4", "", "24 mesi"),
        ("professionalizzante_36", "4", "", "36 mesi"),
        ("L3-terme-36m", "3", "", "36 mesi"),
        ("apprendistato I4 32mesi", "I4", "", "32 mesi"),
        ("1-gruppo-4anni-L5", "5", "gruppo 1", "48 mesi"),
        ("professionalizzante 14bis 4 5 6s", "4 5 6S", "art. 14 bis", ""),
        ("2 sotto", "5 4", "partenza due livelli sotto", ""),
        ("cicli stagionali operai (livelli 3-5)", "3 4 5", "stagionale operai", ""),
        ("gruppo_1_operai", "3 2", "gruppo 1 operai", ""),
        ("gruppo_b3_addetti", "B3", "addetti", ""),
        ("prof_L6_L8_obiettivo_1", "6 7 8", "aree del Mezzogiorno", ""),
        ("qualifica_diploma", "4", "qualifica e diploma", ""),
        ("professional_annex_twelve", "I II", "allegato 12", ""),
        ("area_b_executive_b128", "B128_clerk", "area B direttivi", ""),
        ("professional_level_three", "3", "", ""),
        ("standard", "4", "", ""),
    ],
)
def test_a_track_id_says_only_what_the_title_does_not(
    name: str, levels: str, words: str, length: str
) -> None:
    """Levels and shares are not repeated; the length is read apart."""
    assert words_of(name, levels.split()) == (words, length)


def _track(data: dict[str, Any]) -> dict[str, Any]:
    return {"name": "professionalizzante", "destination_levels": ["4"], **data}


@pytest.mark.parametrize(
    ("first", "second", "names"),
    [
        (
            {"training_months": 36},
            {"training_months": 24},
            ["36 mesi", "24 mesi"],
        ),
        (
            {"categories": ["operaio"]},
            {"categories": ["impiegato"]},
            ["operai", "impiegati"],
        ),
        ({}, {"seasonal": True}, ["", "stagionale"]),
    ],
)
def test_tracks_of_the_same_levels_say_what_differs(
    first: dict[str, Any], second: dict[str, Any], names: list[str]
) -> None:
    """The data tell apart two tracks whose ids do not."""
    assert track_names([_track(first), _track(second)]) == names


@pytest.mark.parametrize(
    ("periods", "length"),
    [
        ([{"months_until": 12}, {"months_until": 30}], "30 mesi"),
        ([{"months_until": 24}, {"months_until": None}], ""),
    ],
)
def test_only_closed_phases_say_how_long_a_track_is(
    periods: list[dict[str, Any]], length: str
) -> None:
    """An open last phase is not the end of the track."""
    tracks = [_track({"periods": periods}), _track({"training_months": 36})]

    assert track_names(tracks) == [length, "36 mesi"]


def test_a_length_that_tells_nothing_apart_is_not_shown() -> None:
    """The table of the phases already shows the months."""
    assert track_names([_track({"name": "professionalizzante_36"})]) == [""]


def test_the_ordinary_track_keeps_its_name_beside_another_programme() -> None:
    """A page with a diploma track says which one is the ordinary."""
    diploma = _track({"name": "qualifica_diploma", "destination_levels": ["3"]})

    assert track_names([_track({}), diploma]) == [
        "professionalizzante",
        "qualifica e diploma",
    ]


def test_the_name_closes_the_title_of_the_track() -> None:
    """A track with nothing more to say has the levels only."""
    lines = apprentice_lines([_track({"name": "standard"})])
    assert '    ??? note "Per il livello 4"' in lines


@pytest.mark.parametrize("path", _AGREEMENTS, ids=lambda path: path.stem)
def test_no_contract_page_shows_an_id_or_two_equal_titles(path: Path) -> None:
    """Every title of a page is its own and is made of words."""
    tracks = json.loads(path.read_text(encoding="utf-8")).get("apprenticeship", [])
    names = track_names(tracks)
    titles = Counter(
        (tuple(track.get("destination_levels", [])), name)
        for track, name in zip(tracks, names, strict=True)
    )

    assert [title for title, count in titles.items() if count > 1] == []
    assert [
        name
        for name in names
        if re.search(r"_|\b(dest|destinazione|prof|professional|sotto\d)\b", name)
    ] == []
