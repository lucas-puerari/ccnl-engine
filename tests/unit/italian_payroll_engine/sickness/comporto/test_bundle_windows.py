"""The comporto windows of Ortofrutticoli and Calzaturiero, by hand.

Ortofrutticoli art. 25 (FLAI text of 19 July 2024, p. 17): 180 days "in un
anno solare", "365 giorni computati o dalla data del primo episodio
morboso". 100 days from 1 October 2025, then an illness from 1 March 2026:
both lie in the year from 1 October 2025, so its day 80 is the 180th and day
81 is past the comporto (the calendar year counted 8 + 81 days only). An
illness from 1 February 2026 after one of 150 days from 1 January 2025
opens a new year: its day 150 is within the comporto.

Calzaturiero art. 58 B (renewal of 17 July 2024, pp. 16-17): 394 days of one
illness, "con esclusione, per entrambi i limiti, dei periodi di ricovero
ospedaliero". One illness from 1 January 2026 with 20 days of hospital in
February reaches the comporto on day 414 and passes it on day 415; without
the stay, on day 394 and 395. Arts. 86 and 108: 100% to day 180, 50% from
day 181 (the seventh month).
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.cumulation.rules import SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.indemnity.models import InpsSickPayRates
    from italian_payroll_engine.sickness.integration.models import SicknessRules

_ONE = Decimal(1)


def _rules(slug: str) -> SicknessRules:
    work = load_ccnl(slug).work_rules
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


def _beyond(
    slug: str, episode: SicknessEpisode, nth: int, *earlier: SicknessEpisode
) -> bool:
    year = YearTreatment(
        _rules(slug), episode, earlier, SicknessWorker(), lambda _i: _ONE
    )
    return year.day(nth, episode.started_on + timedelta(days=nth - 1)).beyond_comporto


@pytest.mark.parametrize(("nth", "beyond"), [(80, False), (81, True)])
def test_ortofrutticoli_sums_two_illnesses_across_1_january(
    nth: int, *, beyond: bool
) -> None:
    """The year from the first episode holds both illnesses."""
    earlier = _episode("a", date(2025, 10, 1), 100)
    episode = _episode("b", date(2026, 3, 1), 100)

    assert _beyond("ortofrutticoli-agrumari", episode, nth, earlier) is beyond


def test_ortofrutticoli_opens_a_new_year_after_the_first_ends() -> None:
    """An illness after the year of the first episode counts on its own."""
    earlier = _episode("a", date(2025, 1, 1), 150)
    episode = _episode("b", date(2026, 2, 1), 160)

    assert not _beyond("ortofrutticoli-agrumari", episode, 150, earlier)
    assert _beyond("ortofrutticoli-agrumari", episode, 181, earlier)


@pytest.mark.parametrize(("nth", "beyond"), [(31, True), (32, False), (60, False)])
def test_ortofrutticoli_an_illness_over_the_end_of_the_year(
    nth: int, *, beyond: bool
) -> None:
    """150 days from 1 January 2025, then 60 from 1 December 2025.

    Day 31 (31 December) is the 181st of the year from 1 January 2025; on 1
    January 2026 a new year opens with the illness running: day 32 counts 1.
    """
    earlier = _episode("a", date(2025, 1, 1), 150)
    episode = _episode("b", date(2025, 12, 1), 60)

    assert _beyond("ortofrutticoli-agrumari", episode, nth, earlier) is beyond


@pytest.mark.parametrize(
    ("stays", "nth", "beyond"),
    [
        ((), 394, False),
        ((), 395, True),
        (((date(2026, 2, 1), date(2026, 2, 20)),), 414, False),
        (((date(2026, 2, 1), date(2026, 2, 20)),), 415, True),
    ],
)
def test_calzaturiero_leaves_the_hospital_out_of_one_illness(
    stays: tuple[tuple[date, date], ...], nth: int, *, beyond: bool
) -> None:
    """394 days of one illness, the 20 hospital days not counted."""
    episode = _episode("a", date(2026, 1, 1), 430, stays)

    assert _beyond("calzaturiero-assocalzaturifici", episode, nth) is beyond


@pytest.mark.parametrize(
    ("nth", "rate"),
    [(1, _ONE), (180, _ONE), (181, Decimal("0.5")), (394, Decimal("0.5"))],
)
def test_calzaturiero_pays_half_from_the_seventh_month(nth: int, rate: Decimal) -> None:
    """Arts. 86 and 108: full to the sixth month, half to the comporto."""
    pay = SickPayRules(
        inps=cast("InpsSickPayRates", None),
        inps_cover=True,
        ccnl=_rules("calzaturiero-assocalzaturifici"),
    )

    assert pay.target_rate(nth) == rate
