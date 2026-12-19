"""Ceramica sanitaria art. 37: what the comporto count leaves out.

CCNL 28 July 2014, PDF p. 60: "a) non saranno tenuti in considerazione i
periodi di ricovero ospedaliero fino ad un massimo di 60 giorni complessivi
di calendario"; letter b) as amended on 22 July 2024 (p. 4): for
"patologie oncologiche, Sclerosi Laterale Amiotrofica (SLA), Parkinson e
Alzheimer i giorni di assenza [...] richiesti per terapie salvavita [...]
fino ad un massimo di periodo pari al 100% del periodo di comporto
spettante".  Comporto 243, 304 and 365 days by seniority (8, 10, 12 months)
over 36 months.  The stays of a serious illness count under the 60; its
therapy days alone under the comporto of the band.
"""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.sickness.comporto.rules import excluded_days
from ccnl_engine.sickness.models import SicknessEpisode

pytestmark = pytest.mark.census("ceramica-sanitaria-stoviglieria-confindustria")

_START = date(2026, 1, 1)
_RULES = load_ccnl("ceramica-sanitaria-stoviglieria-confindustria").work_rules
assert _RULES is not None
assert _RULES.sickness_rules is not None
_WINDOWS = _RULES.sickness_rules.comporto_windows


def _day(n: int) -> date:
    return _START + timedelta(days=n)


def _episode(
    first: int,
    last: int,
    stay: tuple[int, int] | None = None,
    therapy: range = range(0),
    *,
    serious: bool | None = None,
) -> SicknessEpisode:
    return SicknessEpisode(
        "a",
        _day(first),
        _day(last),
        hospital_stays=None if stay is None else ((_day(stay[0]), _day(stay[1])),),
        excluded_comporto_days=tuple(_day(n) for n in therapy) or None,
        serious_illness=serious,
    )


def test_hospital_stays_up_to_60_days() -> None:
    """A stay of 90 days: 60 left out."""
    episode = _episode(0, 99, (0, 89))

    assert excluded_days(_WINDOWS[0], (episode,), _day(0), _day(99)) == 60


@pytest.mark.parametrize(
    ("band", "therapy", "left_out"),
    [(0, 300, 243), (1, 300, 300), (2, 400, 365)],
    ids=["8-months", "10-months", "12-months"],
)
def test_therapy_days_up_to_the_whole_comporto(
    band: int, therapy: int, left_out: int
) -> None:
    """Therapy days of an oncological illness: up to the comporto of the band."""
    episode = _episode(0, 499, therapy=range(therapy), serious=True)

    assert excluded_days(_WINDOWS[band], (episode,), _day(0), _day(499)) == left_out


def test_the_stays_and_the_therapies_of_a_serious_illness_add_up() -> None:
    """90 days in hospital and 100 of therapy: 60 + 100 left out."""
    episode = _episode(0, 299, (0, 89), range(100, 200), serious=True)

    assert excluded_days(_WINDOWS[0], (episode,), _day(0), _day(299)) == 160


def test_the_therapy_days_of_an_illness_that_is_not_serious_count() -> None:
    """Without a serious illness the therapy days stay in the count."""
    episode = _episode(0, 199, therapy=range(100))

    assert excluded_days(_WINDOWS[0], (episode,), _day(0), _day(199)) == 0


def test_the_comporto_by_seniority_over_36_months() -> None:
    """8, 10, 12 months up to 3, to 6 and beyond 6 years, x 365/12."""
    assert [
        (w.seniority_months_from, w.window_months, w.comporto_days) for w in _WINDOWS
    ] == [(0, 36, 243), (36, 36, 304), (72, 36, 365)]
