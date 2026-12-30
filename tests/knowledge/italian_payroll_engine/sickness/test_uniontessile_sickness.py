"""Uniontessile art. 64 and art. 14 Parte Operai: pay by day, comporto by sector.

Operaio level 1, textile sector, INPS of the test at 50% from day 4:

- an ordinary ten-day episode: 50% on days 1-3, the full pay on days 4-10;
- 390 days of sickness in the 909 days before, then an episode from 10
  January 2026: its fourth day is the 394th of the window, the fifth is past
  the comporto.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import SickDayKind, classify_days
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.models import (
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

_INPS = InpsSickPayRates(
    carenza_days=3,
    bands=[SickPayBand(day_from=4, day_to=180, rate=Decimal("0.5"))],
    annual_max_days=180,
    coverage=(SickPayCoverage(covered=True, source="test: every worker"),),
)
_HIRED = date(2020, 1, 1)


def _days(
    episode: SicknessEpisode, history: SicknessHistory
) -> dict[int, tuple[SickDayKind, Decimal]]:
    rules = load_ccnl("tessile-pmi-uniontessile").work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    worker = SicknessWorker(
        seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        hired_on=_HIRED,
    )
    pay = SickPayRules(
        inps=_INPS, inps_cover=True, ccnl=rules.sickness_rules, worker=worker
    )
    span = (episode.started_on, episode.ended_on)
    return {
        s.first_index + n: (s.kind, s.worker_rate)
        for s in classify_days(episode, span, history, pay)
        for n in range((s.last - s.first).days + 1)
    }


@pytest.mark.census("tessile-pmi-uniontessile")
def test_an_ordinary_episode_of_ten_days() -> None:
    """Half on the waiting days, then the full pay."""
    days = _days(
        SicknessEpisode("a", date(2026, 3, 2), date(2026, 3, 11)), SicknessHistory()
    )

    assert {d: rate for d, (_, rate) in days.items()} == {
        **dict.fromkeys(range(1, 4), Decimal("0.5")),
        **dict.fromkeys(range(4, 11), Decimal(1)),
    }


@pytest.mark.census("tessile-pmi-uniontessile")
def test_past_the_window_the_comporto_ends() -> None:
    """390 earlier days: the fifth day of the new episode is the 395th."""
    earlier = SicknessEpisode("old", date(2024, 6, 1), date(2025, 6, 25))
    episode = SicknessEpisode("new", date(2026, 1, 10), date(2026, 1, 19))
    days = _days(episode, SicknessHistory((earlier,)))

    assert days[4][0] is not SickDayKind.BEYOND_COMPORTO
    assert days[5][0] is SickDayKind.BEYOND_COMPORTO


@pytest.mark.census("tessile-pmi-uniontessile")
def test_a_serious_illness_reaches_fifteen_months() -> None:
    """One long illness: ordinary past day 394, serious past day 455."""
    first_past = []
    for serious in (False, True):
        episode = SicknessEpisode(
            "long", date(2025, 1, 1), date(2026, 4, 30), serious_illness=serious
        )
        days = _days(episode, SicknessHistory())
        first_past.append(
            min(
                d
                for d, (kind, _) in days.items()
                if kind is SickDayKind.BEYOND_COMPORTO
            )
        )

    assert first_past == [395, 456]
