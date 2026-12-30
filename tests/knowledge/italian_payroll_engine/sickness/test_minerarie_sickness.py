"""Attività minerarie art. 40: full net pay, then half, by service.

Level 1S (a quadro), one episode from 1 January 2026, no earlier sickness;
INPS of the test at 50% from day 4 to day 180.  Up to three years of
service: full pay to day 90, half from day 91.  Over six years: full pay to
day 150.  No unpaid waiting days.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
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
    bands=[SickPayBand(day_from=4, day_to=180, rate=Decimal("0.5"))],
    annual_max_days=180,
    coverage=(SickPayCoverage(covered=True, source="test: every worker"),),
)


def _worker_rates(hired: date) -> list[Decimal]:
    rules = load_ccnl("attivita-minerarie-assorisorse").work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    worker = SicknessWorker(
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        hired_on=hired,
    )
    pay = SickPayRules(
        inps=_INPS, inps_cover=True, ccnl=rules.sickness_rules, worker=worker
    )
    episode = SicknessEpisode("a", date(2026, 1, 1), date(2026, 6, 30))
    span = (episode.started_on, episode.ended_on)
    rates = {
        d: s.worker_rate
        for s in classify_days(episode, span, SicknessHistory(), pay)
        for d in range(s.first_index, s.first_index + (s.last - s.first).days + 1)
    }
    return [rates[day] for day in (3, 4, 91, 92, 151)]


@pytest.mark.census("attivita-minerarie-assorisorse")
@pytest.mark.parametrize(
    ("hired", "expected"),
    [
        (date(2024, 1, 1), ["1", "1", "0.5", "0.5", "0.5"]),
        (date(2019, 1, 1), ["1", "1", "1", "1", "0.5"]),
    ],
    ids=["two_years", "seven_years"],
)
def test_the_days_of_full_and_half_pay(hired: date, expected: list[str]) -> None:
    """Days 3, 4, 91, 92 and 151 of the episode."""
    assert _worker_rates(hired) == [Decimal(x) for x in expected]
