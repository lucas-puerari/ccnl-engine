"""CED, accordo on the apprenticeship of 26 April 2012, art. 17 (PDF pp. 191-192).

"All'apprendista, in caso di malattia, senza ricovero ospedaliero, sarà
riconosciuta un'indennità pari al 100% della retribuzione per un numero
massimo di 12 giorni all'anno.  In caso di ricovero ospedaliero il
trattamento economico per l'apprendista sarà equiparato a quello ordinario
per i dipendenti da CED."  Art. 33 of the CCNL (p. 43) says the same.  Hand
oracle, 2026:

- one illness of 20 days at home: days 1-12 at 100%, from day 13 nothing;
- 8 days at home in February, an illness in May: its day 4 is the 12th day
  of the year, day 5 the 13th;
- a stay of days 1-10, then home: the stay counts for nothing, home days
  11-22 are the 12 integrated, day 23 is not;
- 12 days at home in February, a stay of days 1-5 in May: the stay is still
  integrated past the cap, day 6 at home is not.

The ordinary treatment of a stay is 75% of the net pay on days 4 to 20 (art.
145): the engine pays 100% on them, more than the clause, and the census keeps
that row open.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import Apprentice, Permanent
from italian_payroll_engine.sickness.cumulation.rules import SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.integration.models import SicknessRules

pytestmark = pytest.mark.census("ced-assoced")

_CED = load_ccnl("ced-assoced")
_ONE = Decimal(1)
_ZERO = Decimal(0)


def _apprentice() -> SicknessRules:
    work = with_sickness_variant(_CED, None, Apprentice(months_elapsed=6)).work_rules
    assert work is not None
    assert work.sickness_rules is not None
    return work.sickness_rules


def _episode(
    name: str,
    start: date,
    days: int,
    stays: tuple[tuple[date, date], ...] = (),
) -> SicknessEpisode:
    return SicknessEpisode(
        name, start, start + timedelta(days=days - 1), hospital_stays=stays
    )


def _rates(
    episode: SicknessEpisode, *earlier: SicknessEpisode, days: tuple[int, ...]
) -> list[tuple[Decimal, Decimal]]:
    year = YearTreatment(
        _apprentice(), episode, earlier, SicknessWorker(), lambda _i: _ONE
    )
    treated = [
        year.day(nth, episode.started_on + timedelta(days=nth - 1)) for nth in days
    ]
    return [(t.rate, t.carenza_rate) for t in treated]


def test_the_apprentices_take_the_cap_the_others_do_not() -> None:
    """12 days a year, the stays left out; a permanent worker has no cap."""
    rules = _apprentice()
    work = with_sickness_variant(_CED, None, Permanent()).work_rules
    assert work is not None
    assert work.sickness_rules is not None

    assert (rules.integration_year_days, rules.integration_year_hospital_exempt) == (
        12,
        True,
    )
    assert rules.full_pay_integration_rate == rules.carenza_integration_rate == _ONE
    assert work.sickness_rules.integration_year_days is None


def test_twelve_days_at_home_then_nothing() -> None:
    """Day 12 at 100%, carenza included; day 13 neither."""
    episode = _episode("a", date(2026, 3, 2), 20)

    assert _rates(episode, days=(1, 12, 13, 20)) == [
        (_ONE, _ONE),
        (_ONE, _ONE),
        (_ZERO, _ZERO),
        (_ZERO, _ZERO),
    ]


def test_the_days_of_the_year_add_up() -> None:
    """8 days in February: the May illness is integrated up to its day 4."""
    earlier = _episode("a", date(2026, 2, 2), 8)
    episode = _episode("b", date(2026, 5, 4), 10)

    assert [r for r, _ in _rates(episode, earlier, days=(4, 5))] == [_ONE, _ZERO]


def test_a_stay_does_not_count() -> None:
    """Days 1-10 in hospital; home days 11-22 are the 12, day 23 is past."""
    start = date(2026, 3, 2)
    episode = _episode("a", start, 30, ((start, start + timedelta(days=9)),))

    assert [r for r, _ in _rates(episode, days=(1, 10, 11, 22, 23))] == [
        _ONE,
        _ONE,
        _ONE,
        _ONE,
        _ZERO,
    ]


def test_a_stay_past_the_cap_is_still_integrated() -> None:
    """12 days used in February: a May stay is integrated, the day home not."""
    earlier = _episode("a", date(2026, 2, 2), 12)
    start = date(2026, 5, 4)
    episode = _episode("b", start, 8, ((start, start + timedelta(days=4)),))

    assert [r for r, _ in _rates(episode, earlier, days=(1, 5, 6))] == [
        _ONE,
        _ONE,
        _ZERO,
    ]
