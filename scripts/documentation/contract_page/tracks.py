"""The names of the apprenticeship tracks, from their ids to words.

A track id says for the data which track it is.  The title of the page
already says the destination levels and the table shows months and pay, so
only what else tells a track apart is written.
"""

from __future__ import annotations

import re
from typing import Any, Final

#: Rewritings of a whole id, in order, before it is read word by word.
_PHRASES: Final = tuple(
    (re.compile(pattern), text)
    for pattern, text in (
        (r"^professional_level_.*|\bstandard\b|\btrack [a-z]\b", ""),
        (r"\b(\d+) gruppo\b", r"gruppo \1"),
        (r"\b(\d)sp\b", r"gruppo \1"),
        (r"\b(\d+)anni\b", lambda found: f"{int(found[1]) * 12}mesi"),
        (r"\b(\d+) ?(?:m|mesi)\b", r"\1mesi"),
        (r"\bprevigente (\d{4})\b", r"(regole_del_CCNL_\1)"),
        (r"\bautomatico it\b", "percorso_automatico_area_tecnica"),
        (r"\bcontratto ante aprile (\d{4})\b", r"assunti_prima_di_aprile_\1"),
        (r"\bobiettivo 1\b", "aree_del_Mezzogiorno"),
        (r"\bcicli stagionali\b|\bseasonal\b.*", "stagionale"),
        (r"\b14bis\b", "art._14_bis"),
        (r"\bqualifica diploma\b", "qualifica e diploma"),
        (r"\balta formazione ricerca\b", "alta formazione e ricerca"),
        (r"\b2 sotto\b", "partenza_due_livelli_sotto"),
        (r"\b1 sotto\b", "partenza_un_livello_sotto"),
        (r"\b0 sotto\b", "partenza_al_livello_finale"),
        (r"\bmeta\b|\bby halves\b", "in_due_metà"),
        (r"\btechnical administrative degree\b", "con laurea"),
        (r"\bcertificate\b", "con attestato di qualifica"),
        (r"\bfirst period\b", "primo periodo"),
        (r"\bsecond period\b", "secondo periodo"),
        (r"\bannex twelve\b", "allegato 12"),
        (r"\breservations operator\b", "addetti alle prenotazioni"),
        (r"\bspecialized worker\b", "operai specializzati"),
        (r"\bfigure (\d+) anni\b", r"figure_da_\1_anni"),
    )
)

#: Italian for the other words of the ids.
_WORDS: Final = {
    "abb": "abbigliamento",
    "ata": "ATA",
    "bakery": "panificazione",
    "breve": "durata breve",
    "concept": "di concetto",
    "drivers": "autisti",
    "esteso": "durata lunga",
    "executive": "direttivi",
    "oss": "OSS",
    "pmi": "PMI",
    "specialist": "specialisti",
    "technical": "tecnici",
    "textile": "tessile",
}

#: Words that repeat the title, the table or the contract.
_NOISE: Final = frozenset(
    re.findall(
        r"\w+",
        "a and apprendistato autoscuole available bis bottom categoria categories"
        " category dest destinazione eight five floor four level levels livelli"
        " livello nine one panif position positions prof professional"
        " professionalizzante progression seven sesto six super terme three to two",
    )
)

#: Words after which a number or a letter names a group.
_HEADS: Final = frozenset({"allegato", "area", "gruppo", "tabella"})

#: Programmes beside which the ordinary track keeps its name.
_OTHER_PROGRAMMES: Final = ("qualifica e diploma", "alta formazione")

_CATEGORIES: Final = {"operaio": "operai", "impiegato": "impiegati"}


def _repeats_level(word: str, levels: set[str]) -> bool:
    """Tell whether a word of an id only names destination levels.

    Returns:
        True for ``4b``, ``l4``, ``i5i6`` or the letter of ``D1``.
    """
    if word in levels or word.removeprefix("l") in levels:
        return True
    if len(word) == 1 and word.isalpha():
        return any(level.startswith(word) for level in levels)
    return any(word == first + second for first in levels for second in levels)


def _length_of(word: str, levels: set[str]) -> str:
    """Return the months a word states.

    A number of at least twelve that names no level is a length too.

    Returns:
        The number, or empty for any other word.
    """
    if stated := re.fullmatch(r"(\d+)mesi", word):
        return stated[1]
    if word.isdigit() and int(word) >= 12 and word not in levels:
        return word
    return ""


def _adds(word: str, levels: set[str]) -> bool:
    """Tell whether a word says something the title and the table do not.

    Returns:
        False for a number, a level or a word every track has.
    """
    return not (word.isdigit() or word in _NOISE or _repeats_level(word, levels))


def _word_by_word(text: str, levels: set[str]) -> tuple[str, str]:
    """Split the words of an id into what it adds and the length it states.

    Returns:
        The words kept, and the length as ``36 mesi`` or empty.
    """
    kept: list[str] = []
    months = ""
    for word in text.split():
        head = kept[-1] if kept and kept[-1] in _HEADS else ""
        if head and (word.isdigit() or len(word) == 1):
            kept.append(word.upper())
        elif head == "gruppo" and _names_level_of_group(word, levels):
            kept.pop()
        elif length := _length_of(word, levels):
            months = months or length
        elif _adds(word, levels):
            kept.append(_WORDS.get(word, word).replace("_", " "))
    return " ".join(kept), f"{months} mesi" if months else ""


def _names_level_of_group(word: str, levels: set[str]) -> bool:
    """Tell whether the word after ``gruppo`` is a level, not a group.

    Returns:
        True for a destination level or a code such as ``a2`` or ``b3s``.
    """
    return word in levels or re.fullmatch(r"[a-z]\d\w*", word) is not None


def words_of(name: str, levels: list[str]) -> tuple[str, str]:
    """Return what a track id says beyond its levels and shares.

    Returns:
        The words and the length, as ``("gruppo 1", "48 mesi")``; each is
        empty when the id does not say it.
    """
    if name.startswith("professional_level_"):
        return "", ""
    text = re.sub(r"[_\-()\s]+", " ", name.lower()).strip()
    for pattern, replacement in _PHRASES:
        text = pattern.sub(replacement, text)
    known = {level.lower() for level in levels}
    known |= {level.split("_")[0] for level in known}
    return _word_by_word(text, known)


def _length(track: dict[str, Any], stated: str) -> str:
    """Return the length of a track: of its id, its data or its closed phases.

    Returns:
        ``36 mesi``; empty for a track whose end is not in the data.
    """
    ends = [period.get("months_until") for period in track.get("periods", [])]
    months = track.get("training_months") or track.get("maximum_months")
    if not months and ends and ends[-1]:
        months = ends[-1]
    return stated or (f"{months} mesi" if months else "")


def _differences(track: dict[str, Any], stated: str) -> tuple[str, ...]:
    """Return what the data of a track say that another track may not.

    Returns:
        Season, categories, subsectors and length, empty where not stated.
    """
    categories = track.get("categories", [])
    return (
        "stagionale" if track.get("seasonal") else "",
        " e ".join(_CATEGORIES.get(item, item) for item in categories),
        " e ".join(item.replace("_", " ") for item in track.get("subsectors", [])),
        _length(track, stated),
    )


def _join(name: str, more: str) -> str:
    """Add to a name what it does not say yet.

    Returns:
        Both separated by a comma, or the name alone.
    """
    return name if not more or more in name else ", ".join(filter(None, (name, more)))


def _tell_apart(
    levels: list[tuple[str, ...]],
    names: list[str],
    differences: list[tuple[str, ...]],
) -> list[str]:
    """Add to tracks with equal titles the first fact that tells all apart.

    Returns:
        The names, one a track.
    """
    titles = list(zip(levels, names, strict=True))
    told = list(names)
    for title in set(titles):
        alike = [index for index, other in enumerate(titles) if other == title]
        if len(alike) < 2:
            continue
        for column in zip(*(differences[index] for index in alike), strict=True):
            if len(set(column)) == len(alike):
                for index, more in zip(alike, column, strict=True):
                    told[index] = _join(told[index], more)
                break
    return told


def track_names(tracks: list[dict[str, Any]]) -> list[str]:
    """Return the name of every track of a contract, in the order given.

    Tracks for the same levels say their category, and those still alike what
    else in their data differs.  Beside another programme, the ordinary track
    keeps its name.

    Returns:
        One name a track; empty where its levels are enough.
    """
    ids = [str(track.get("name") or track.get("type", "")) for track in tracks]
    levels = [tuple(track.get("destination_levels", [])) for track in tracks]
    read = [words_of(name, list(own)) for name, own in zip(ids, levels, strict=True)]
    differences = [
        _differences(track, stated)
        for track, (_, stated) in zip(tracks, read, strict=True)
    ]
    names = [
        _join(words, difference[1]) if levels.count(own) > 1 else words
        for (words, _), own, difference in zip(read, levels, differences, strict=True)
    ]
    names = _tell_apart(levels, names, differences)
    if any(name.startswith(_OTHER_PROGRAMMES) for name in names):
        return [
            name or ("professionalizzante" if own.startswith("prof") else "")
            for name, own in zip(names, ids, strict=True)
        ]
    return names
