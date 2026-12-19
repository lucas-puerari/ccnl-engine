"""Igiene ambientale: capped comporto exclusions and the apprentice comporto.

Art. 43 B: 365 days in the 1,095 before the day; the hospital stays left
out up to 120 days, the stays and therapy days of a serious illness up to
300 (cc. 3-4).  Art. 14 c. 14: an apprentice keeps the job for 240 days,
with 80 and 200.  Each day once; the days of a serious illness count
against the 300 only.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.sickness.comporto.models import (
    ApprenticeWindow,
    ComportoExclusions,
    ComportoWindow,
)
from ccnl_engine.sickness.comporto.rules import excluded_days, for_worker
from ccnl_engine.sickness.cumulation.rules import SicknessWorker
from ccnl_engine.sickness.cumulation.year.rules import YearTreatment
from ccnl_engine.sickness.models import SicknessEpisode

_ONE = Decimal(1)
_START = date(2026, 1, 1)
_WINDOW = ComportoWindow(
    seniority_months_from=0,
    window_months=36,
    window_days=1095,
    comporto_days=365,
    exclusions=ComportoExclusions(hospital_max_days=120, serious_max_days=300),
    apprentice=ApprenticeWindow(
        comporto_days=240,
        exclusions=ComportoExclusions(hospital_max_days=80, serious_max_days=200),
    ),
)


def _day(n: int) -> date:
    return _START + timedelta(days=n)


def _episode(
    name: str,
    first: int,
    last: int,
    stay: tuple[int, int] | None = None,
    therapy: tuple[int, ...] = (),
    *,
    serious: bool | None = None,
) -> SicknessEpisode:
    return SicknessEpisode(
        name,
        _day(first),
        _day(last),
        hospital_stays=None if stay is None else ((_day(stay[0]), _day(stay[1])),),
        excluded_comporto_days=tuple(_day(n) for n in therapy) or None,
        serious_illness=serious,
    )


def test_hospital_stays_left_out_up_to_120() -> None:
    """A stay of 150 days: 120 left out."""
    stay = _episode("a", 0, 199, (10, 159))
    assert excluded_days(_WINDOW, (stay,), _day(0), _day(199)) == 120


def test_a_serious_illness_uses_the_300_alone() -> None:
    """Stays of 100 days and 50 therapy days, one counted twice: 149, not 120."""
    serious = _episode("a", 0, 299, (0, 99), (99, *range(200, 249)), serious=True)
    assert excluded_days(_WINDOW, (serious,), _day(0), _day(299)) == 149


def test_separate_illnesses_each_use_their_maximum() -> None:
    """130 hospital days of an ordinary illness and 320 of a serious one."""
    ordinary = _episode("a", 0, 129, (0, 129))
    serious = _episode("b", 200, 519, (200, 519), serious=True)
    total = excluded_days(_WINDOW, (ordinary, serious), _day(0), _day(600))
    assert total == 120 + 300


def test_therapy_days_of_an_illness_not_serious_count_nothing() -> None:
    """Only a serious illness leaves its therapy days out."""
    ordinary = _episode("a", 0, 99, None, (5, 6, 7))
    assert excluded_days(_WINDOW, (ordinary,), _day(0), _day(99)) == 0


def test_days_outside_the_span_are_not_left_out() -> None:
    """The stay counts from the first day of the window to the day."""
    stay = _episode("a", 0, 99, (0, 99))
    assert excluded_days(_WINDOW, (stay,), _day(50), _day(59)) == 10


def test_a_window_without_exclusions_leaves_nothing_out() -> None:
    """The other CCNLs."""
    plain = _WINDOW.model_copy(update={"exclusions": None})
    stay = _episode("a", 0, 99, (0, 99))
    assert excluded_days(plain, (stay,), _day(0), _day(99)) == 0


def test_the_apprentice_window() -> None:
    """240 days, 80 and 200; the others keep the window, none without one."""
    apprentice = SicknessWorker(apprentice=True)
    own = for_worker(_WINDOW, apprentice)
    assert own is not None
    assert own.comporto_days == 240
    assert own.exclusions == ComportoExclusions(
        hospital_max_days=80, serious_max_days=200
    )
    assert own.apprentice is None
    assert for_worker(_WINDOW, SicknessWorker()) is _WINDOW
    plain = _WINDOW.model_copy(update={"apprentice": None})
    assert for_worker(plain, apprentice) is plain
    assert for_worker(None, apprentice) is None


def _year(episode: SicknessEpisode, worker: SicknessWorker) -> YearTreatment:
    rules = load_ccnl("igiene-ambientale-utilitalia").work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    return YearTreatment(rules.sickness_rules, episode, (), worker, lambda _i: _ONE)


def test_a_long_stay_keeps_the_job_past_365_days() -> None:
    """100 days in hospital: day 465 counts 365, day 466 is past the comporto."""
    episode = _episode("a", 0, 499, (0, 99))
    year = _year(episode, SicknessWorker())
    assert not year.day(465, _day(464)).beyond_comporto
    assert year.day(466, _day(465)).beyond_comporto


def test_an_apprentice_is_past_the_comporto_after_240_days() -> None:
    """241 days without a stay: past the apprentice comporto."""
    episode = _episode("a", 0, 300)
    year = _year(episode, SicknessWorker(apprentice=True))
    assert not year.day(240, _day(239)).beyond_comporto
    assert year.day(241, _day(240)).beyond_comporto


def test_serious_stays_apart_split_the_stays_from_the_therapy() -> None:
    """Ceramica: a serious illness's stays under the hospital cap, therapy apart.

    Stays of 100 days and 50 therapy days, one of them in hospital: 60 of
    the stays, 49 therapy days; the same day is never left out twice.
    """
    apart = _WINDOW.model_copy(
        update={
            "exclusions": ComportoExclusions(
                hospital_max_days=60, serious_max_days=300, serious_stays_apart=True
            )
        }
    )
    serious = _episode("a", 0, 299, (0, 99), (99, *range(200, 249)), serious=True)
    assert excluded_days(apart, (serious,), _day(0), _day(299)) == 60 + 49
