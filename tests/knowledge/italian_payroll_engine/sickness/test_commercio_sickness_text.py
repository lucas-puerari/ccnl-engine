"""Commercio Confcommercio arts. 190 and 191, sickness in the 2026 text.

PDF pp. 208-209:

- comporto of 180 days "in un anno solare" (art. 190): 365 days "il cui
  inizio deve farsi coincidere con il giorno in cui si sia verificata una
  qualsiasi assenza per malattia" (Cass. 20 February 2023 n. 5288, point 29,
  on the same words), so the 365 days that end on the sick day;
- the employer tops the INPS indemnity up to 100% of the net daily pay for
  the three days of carenza, 75% for days 4 to 20, 100% from day 21
  (art. 191 b);
- the carenza paid at 100% for the first two events of the calendar year,
  66% for the third, 50% for the fourth, none from the fifth (art. 191,
  second paragraph).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.models import SicknessEpisode

_WORK = load_ccnl("commercio-confcommercio").work_rules
_RULES = None if _WORK is None else _WORK.sickness_rules


def _year(
    episode: SicknessEpisode, *earlier: SicknessEpisode, known_from: date | None = None
) -> YearTreatment:
    assert _RULES is not None
    worker = SicknessWorker(hired_on=date(2020, 1, 1), known_from=known_from)
    return YearTreatment(_RULES, episode, earlier, worker, lambda _: Decimal(1))


def _beyond(treatment: YearTreatment, day: date) -> bool:
    index = (day - treatment.episode.started_on).days + 1 + treatment.offset
    return treatment.day(index, day).beyond_comporto


@pytest.mark.census("commercio-confcommercio")
def test_the_comporto_of_art_190() -> None:
    """180 days in 365, 1 January starts nothing again.

    Ill without a break from 1 September 2025: 30 + 31 + 30 + 31 + 31 + 27
    days are the 180, to 27 February 2026.
    """
    assert _RULES is not None
    (window,) = _RULES.comporto_windows
    assert (window.comporto_days, window.window_days) == (180, 365)

    year = _year(SicknessEpisode("long", date(2025, 9, 1), date(2026, 6, 30)))

    assert not _beyond(year, date(2026, 2, 27))
    assert _beyond(year, date(2026, 2, 28))


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("first", "last", "day", "beyond"),
    [
        (date(2025, 6, 16), date(2025, 12, 12), date(2026, 6, 15), True),
        (date(2025, 6, 16), date(2025, 12, 12), date(2026, 6, 16), False),
        (date(2027, 6, 16), date(2027, 12, 12), date(2028, 6, 14), True),
        (date(2027, 6, 16), date(2027, 12, 12), date(2028, 6, 15), False),
    ],
    ids=["day-365", "day-366", "leap-day-365", "leap-day-366"],
)
def test_the_365_days_end_on_the_sick_day(
    first: date, last: date, day: date, *, beyond: bool
) -> None:
    """180 days of illness, then one day the 365 days after their first day.

    On the 365th day the 180 and the day are 181; on the 366th the first one
    is out and they are 180.  Over 29 February 2028 the 365th day is 14 June,
    twelve months would hold the 366 days to the 15th.
    """
    assert (last - first).days + 1 == 180
    before = SicknessEpisode("before", first, last)

    assert _beyond(_year(SicknessEpisode("now", day, day), before), day) is beyond


@pytest.mark.census("commercio-confcommercio")
def test_the_relapses_of_an_illness_spread_over_more_than_365_days() -> None:
    """Fifteen days a month for thirteen months: 195 days, never 181 in 365.

    Ill from the 1st to the 15th of each month from January 2025; the 365
    days to 15 January 2026 begin on 16 January 2025: 11 x 15 + 15 = 180.
    """
    months = [date(2025, m, 1) for m in range(1, 13)] + [date(2026, 1, 1)]
    names = [f"m{n}" for n in range(len(months))]
    chain = [
        SicknessEpisode(
            name,
            first,
            first.replace(day=15),
            relapse_of=names[n - 1] if n else None,
        )
        for n, (name, first) in enumerate(zip(names, months, strict=True))
    ]
    now = _year(chain[-1], *chain[:-1])
    now = replace(now, offset=180)

    assert now.day(195, date(2026, 1, 15)).beyond_comporto is False


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("start", "known_from", "asked"),
    [
        (date(2026, 3, 2), date(2026, 1, 1), True),
        (date(2026, 3, 2), date(2025, 8, 30), True),
        (date(2026, 3, 2), date(2025, 8, 29), False),
        (date(2026, 7, 6), date(2026, 1, 1), False),
        (date(2026, 3, 2), None, False),
    ],
    ids=["march", "169-days-unknown", "168-days-unknown", "july", "all-known"],
)
def test_the_sickness_of_the_year_before_is_asked_when_it_matters(
    start: date, known_from: date | None, *, asked: bool
) -> None:
    """Twelve days of illness, the days before the known ones not stated.

    The 365 days to 13 March 2026 begin on 14 March 2025.  Known from 29
    August, the 168 days before it and the twelve are 180; from 30 August
    they are 181.  Those to 17 July 2026 begin on 18 July 2025: 167 days to
    31 December and twelve are 179.
    """
    episode = SicknessEpisode("now", start, start + timedelta(days=11))

    assert _year(episode, known_from=known_from).history_reach is asked


@pytest.mark.census("commercio-confcommercio")
def test_the_measures_of_art_191() -> None:
    """100% carenza, 75% days 4-20, 100% from day 21, of the net daily pay."""
    assert _RULES is not None
    bands = [(b.day_from, b.day_until, b.integration_rate) for b in _RULES.day_bands]

    assert _RULES.carenza_integration_rate == Decimal(1)
    assert bands == [(4, 21, Decimal("0.75")), (21, None, Decimal(1))]
    assert _RULES.net_basis is True


@pytest.mark.census("commercio-confcommercio")
def test_the_carenza_by_event_of_art_191() -> None:
    """66% for the third event, 50% for the fourth, none from the fifth."""
    assert _RULES is not None
    by_event = _RULES.carenza_by_event

    assert by_event is not None
    assert by_event.from_event == 3
    assert list(by_event.rates) == [Decimal("0.66"), Decimal("0.50"), Decimal(0)]
