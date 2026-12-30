"""Radiotelevisive art. 51: half the net pay only where INPS does not pay.

Full net pay for the first 180 days of sickness within 36 months, then half
the net pay for 180 more days, "esclusivamente per i periodi [...] non
coperti dall'intervento economico dell'INPS".  INPS of the tests: three
waiting days, 40% from day 4 to day 180, 180 days a year, so that a day it
pays falls short of the half the CCNL pays on an uncovered day.

- One episode from 1 January 2026: the full pay to day 180 (29 June), then
  INPS stops and the employer pays half: from 30 June the worker has 50%.
- 180 days of sickness in 2025, then an episode from 10 January 2026: the
  chain is past the full pay; the waiting days INPS does not pay get the
  half, the days INPS pays get its 40% and nothing more.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.cumulation.rules import SicknessWorker
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import classify_days
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.models import (
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

_INPS = InpsSickPayRates(
    carenza_days=3,
    bands=[SickPayBand(day_from=4, day_to=180, rate=Decimal("0.4"))],
    annual_max_days=180,
    coverage=(SickPayCoverage(covered=True, source="test: every worker"),),
)


def _rates(
    slug: str, episode: SicknessEpisode, history: SicknessHistory
) -> dict[date, tuple[Decimal, Decimal]]:
    """Return the INPS and worker rate of each day of ``episode``.

    Returns:
        The rates by day.
    """
    work = load_ccnl(slug).work_rules
    assert work is not None
    assert work.sickness_rules is not None
    rules = SickPayRules(
        inps=_INPS,
        inps_cover=True,
        ccnl=work.sickness_rules,
        worker=SicknessWorker(),
    )
    span = (episode.started_on, episode.ended_on)
    assert span[1] is not None
    return {
        date.fromordinal(d): (s.inps_rate, s.worker_rate)
        for s in classify_days(episode, (span[0], span[1]), history, rules)
        for d in range(s.first.toordinal(), s.last.toordinal() + 1)
    }


_SLUGS = ["radiotelevisive-radiofonico", "radiotelevisive-televisivo"]


@pytest.mark.parametrize("slug", _SLUGS)
def test_past_the_full_pay_the_employer_pays_half_where_inps_stops(
    slug: str,
) -> None:
    """Day 180 in full, day 181 (30 June) half, INPS having stopped."""
    episode = SicknessEpisode("a", date(2026, 1, 1), date(2026, 7, 31))
    rates = _rates(slug, episode, SicknessHistory())

    assert rates[date(2026, 1, 2)] == (Decimal(0), Decimal(1))
    assert rates[date(2026, 6, 29)] == (Decimal("0.4"), Decimal(1))
    assert rates[date(2026, 6, 30)] == (Decimal(0), Decimal("0.5"))


@pytest.mark.parametrize("slug", _SLUGS)
def test_a_day_inps_pays_gets_no_half_on_top(slug: str) -> None:
    """The second semester of the count: INPS 40% alone, waiting days half."""
    earlier = SicknessEpisode("old", date(2025, 7, 1), date(2025, 12, 27))
    episode = SicknessEpisode("new", date(2026, 1, 10), date(2026, 1, 31))
    rates = _rates(slug, episode, SicknessHistory((earlier,)))

    assert rates[date(2026, 1, 10)] == (Decimal(0), Decimal("0.5"))
    assert rates[date(2026, 1, 13)] == (Decimal("0.4"), Decimal("0.4"))
