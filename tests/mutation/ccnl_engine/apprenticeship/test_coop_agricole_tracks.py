"""Hand oracle: the apprentices of Cooperative e consorzi agricoli, art. 24.

CCNL of 19 July 2024 (PDF pp. 61-62): "Per gli apprendisti con qualifica di
impiegato non si terrà conto del 5° livello riferito soltanto a qualifiche
operaie. Pertanto, la progressione dei livelli sarà ad esempio la seguente:
7°-6°-4°, 6°-4°-3°."  Seasonal cycles (PDF p. 64): operai to the 3rd-5th,
impiegati to the 1st-4th, "a un livello inferiore a quello di arrivo per
metà del periodo di apprendistato, successivamente [...] al livello di
arrivo".  Ladder np-7-6-5-4-3-2-1.
"""

from __future__ import annotations

from datetime import date

import pytest

from ccnl_engine.apprenticeship.ladder import category_ladders, pay_level
from ccnl_engine.apprenticeship.models import ApprenticeshipUnderClassification
from ccnl_engine.apprenticeship.rules import _apprentice_chain, apprentice_pay_level
from ccnl_engine.apprenticeship.selection import of_contract
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.employment.inputs import Apprentice
from ccnl_engine.errors import MissingRequiredFactError, OutOfScopeError

_CCNL = load_ccnl("cooperative-consorzi-agricoli")
_OPERAIO = WorkerCategory.OPERAIO
_IMPIEGATO = WorkerCategory.IMPIEGATO


def _track(name: str) -> ApprenticeshipUnderClassification:
    track = _CCNL.apprenticeship_track_named(name)
    assert isinstance(track, ApprenticeshipUnderClassification)
    return track


_PROFESSIONAL = _track("professionalizzante (livelli 1-5)")
_SEASONAL_OPERAI = _track("cicli stagionali operai (livelli 3-5)")


def _permanent(months: int) -> Apprentice:
    return Apprentice(months_elapsed=months)


def _seasonal(months: int) -> Apprentice:
    return Apprentice(months_elapsed=months, fixed_term=True, programme_months=12)


@pytest.mark.parametrize(
    ("destination", "category", "levels"),
    [
        ("4", _IMPIEGATO, ("7", "6", "4")),
        ("3", _IMPIEGATO, ("6", "4", "3")),
        ("2", _IMPIEGATO, ("4", "3", "2")),
        ("4", _OPERAIO, ("6", "5", "4")),
        ("3", _OPERAIO, ("5", "4", "3")),
        ("6", _IMPIEGATO, ("np", "6", "6")),
    ],
)
def test_the_professional_progression_by_category(
    destination: str, category: WorkerCategory, levels: tuple[str, ...]
) -> None:
    """Months 0, 12 and 24: the impiegati skip the 5th."""
    paid = tuple(
        apprentice_pay_level(_CCNL, destination, _permanent(m), category)
        for m in (0, 12, 24)
    )
    assert paid == levels


@pytest.mark.parametrize(
    ("destination", "category", "levels"),
    [
        ("5", _OPERAIO, ("6", "5")),
        ("4", _OPERAIO, ("5", "4")),
        ("3", _OPERAIO, ("4", "3")),
        ("4", _IMPIEGATO, ("6", "4")),
        ("3", _IMPIEGATO, ("4", "3")),
        ("1", _IMPIEGATO, ("2", "1")),
    ],
)
def test_the_seasonal_cycles_pay_one_level_below_for_half(
    destination: str, category: WorkerCategory, levels: tuple[str, ...]
) -> None:
    """A 12-month seasonal apprenticeship: month 5 below, month 6 arrived."""
    paid = tuple(
        apprentice_pay_level(_CCNL, destination, _seasonal(m), category) for m in (5, 6)
    )
    assert paid == levels


@pytest.mark.parametrize(
    ("destination", "category"),
    [("1", _OPERAIO), ("2", _OPERAIO), ("6", _OPERAIO), ("5", _IMPIEGATO)],
)
def test_a_seasonal_cycle_outside_the_category_levels_has_no_track(
    destination: str, category: WorkerCategory
) -> None:
    """Operai to the 3rd-5th, impiegati to the 1st-4th only."""
    with pytest.raises(OutOfScopeError, match="no apprenticeship track"):
        apprentice_pay_level(_CCNL, destination, _seasonal(0), category)


def test_an_impiegato_has_no_fifth_level_destination() -> None:
    """The 5th is of operai profiles only."""
    with pytest.raises(OutOfScopeError, match="not a destination of the impiegato"):
        apprentice_pay_level(_CCNL, "5", _permanent(0), _IMPIEGATO)


@pytest.mark.parametrize(("destination", "months"), [("4", 0), ("4", 12), ("3", 0)])
def test_the_category_is_needed_where_it_changes_the_level(
    destination: str, months: int
) -> None:
    """Without the category the skip of the 5th is unknown."""
    with pytest.raises(MissingRequiredFactError, match="depends on the worker"):
        apprentice_pay_level(_CCNL, destination, _permanent(months), None)


@pytest.mark.parametrize(
    ("destination", "months", "level"),
    [("3", 12, "4"), ("2", 0, "4"), ("5", 0, "7"), ("4", 24, "4")],
)
def test_the_category_is_not_needed_elsewhere(
    destination: str, months: int, level: str
) -> None:
    """The same level for operai and impiegati: no category asked."""
    assert apprentice_pay_level(_CCNL, destination, _permanent(months), None) == level


def test_the_seasonal_tracks_differ_by_category() -> None:
    """Both seasonal tracks reach the 3rd and the 4th: the category decides."""
    with pytest.raises(MissingRequiredFactError, match="differ by worker category"):
        apprentice_pay_level(_CCNL, "4", _seasonal(0), None)


def test_a_seasonal_level_of_one_category_needs_no_category() -> None:
    """The 5th is only on the operai track, the 1st on the impiegati one."""
    assert apprentice_pay_level(_CCNL, "5", _seasonal(0), None) == "6"
    assert apprentice_pay_level(_CCNL, "1", _seasonal(0), None) == "2"


def test_a_permanent_apprentice_takes_no_seasonal_track() -> None:
    """The permanent apprentice to the 4th keeps the professional track."""
    candidates = _CCNL.apprenticeship_tracks_for("4")
    kept = of_contract(_CCNL, candidates, _permanent(0), _OPERAIO)
    assert [t.name for t in kept] == ["professionalizzante (livelli 1-5)"]
    seasonal = of_contract(_CCNL, candidates, _seasonal(0), _OPERAIO)
    assert [t.name for t in seasonal] == ["cicli stagionali operai (livelli 3-5)"]


def test_a_ccnl_without_seasonal_tracks_keeps_its_tracks() -> None:
    """Commercio has no seasonal track: a fixed-term apprentice keeps them."""
    commercio = load_ccnl("commercio-confcommercio")
    level = commercio.apprenticeship[0].destination_levels[0]
    candidates = commercio.apprenticeship_tracks_for(level)
    fixed = Apprentice(months_elapsed=0, fixed_term=True)
    assert of_contract(commercio, candidates, fixed, None) == candidates


def test_the_level_category_stands_in_for_the_stated_one() -> None:
    """A destination level of a category counts that category's ladder."""
    destination = _CCNL.level_by_code("4").model_copy(update={"category": _IMPIEGATO})
    assert pay_level(_CCNL, _PROFESSIONAL, destination, 2, None).code == "7"


def test_the_ladders_of_each_category() -> None:
    """The whole ladder, then the impiegati one without the 5th."""
    four = _CCNL.level_by_code("4")
    ladders = [
        [lv.code for lv in ladder]
        for ladder in category_ladders(_PROFESSIONAL, _CCNL.levels, four)
    ]
    assert ladders == [
        ["np", "7", "6", "5", "4", "3", "2", "1"],
        ["np", "7", "6", "4", "3", "2", "1"],
    ]
    five = _CCNL.level_by_code("5")
    assert len(list(category_ladders(_PROFESSIONAL, _CCNL.levels, five))) == 1


def test_the_seasonal_operai_track_records_its_limitation() -> None:
    """The pay mode of the seasonal operai is open: the run carries it."""
    level = _CCNL.level_by_code("4")
    chain, pct, code = _apprentice_chain(
        _CCNL,
        level,
        _seasonal(0),
        0,
        frozenset(),
        date(2026, 1, 1),
        worker_category=_OPERAIO,
    )
    assert (pct, code) == (None, "5")
    assert chain.limitations == (
        "cooperative-consorzi-agricoli/seasonal_apprentice_pay_mode",
    )
    permanent, _, _ = _apprentice_chain(
        _CCNL,
        level,
        _permanent(0),
        0,
        frozenset(),
        date(2026, 1, 1),
        worker_category=_OPERAIO,
    )
    assert permanent.limitations == ()
    assert _SEASONAL_OPERAI.limitation == "seasonal_apprentice_pay_mode"
