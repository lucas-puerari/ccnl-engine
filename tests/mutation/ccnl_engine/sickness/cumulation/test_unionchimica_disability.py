"""Unionchimica art. 45, ipotesi of 23 February 2026 (PDF p. 11): 90 more days.

"Per i lavoratori con disabilità certificata ai sensi della Legge n. 68/99
[...] il periodo di conservazione del posto di lavoro, è aumentato di 90
giorni.  Durante tale ulteriore periodo [...] non decorrerà la retribuzione".

The illness of 5 February - 6 December 2024 is 215 working days, the whole
comporto up to 6 years.  A new illness from Monday 12 January 2026 passes it
on its first day; 90 working days on a five-day week are 18 weeks and the two
weekday holidays of 6 April and 1 May: the last is Tuesday 19 May 2026.
An illness from Monday 15 December 2025 passes the comporto before the
renewal, in force from 1 January 2026 (art. 77): nothing is added.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.calendar.holiday.loaders import load_national_holidays
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.seniority.inputs import SeniorityFact, SenioritySource
from ccnl_engine.sickness.cumulation.results import cumulation_report
from ccnl_engine.sickness.cumulation.rules import CumulativeTreatment
from ccnl_engine.sickness.cumulation.worker import SicknessWorker
from ccnl_engine.sickness.models import SicknessEpisode

_START = date(2026, 1, 12)
_LATE = date(2025, 12, 15)
_HOLIDAYS = load_national_holidays()
_YEAR_BEFORE = SicknessEpisode("2024", date(2024, 2, 5), date(2024, 12, 6))


def _treatment(started: date, *, disabled: bool | None) -> CumulativeTreatment:
    work = load_ccnl("chimica-affini-pmi-unionchimica").work_rules
    assert work is not None
    rules = work.sickness_rules
    assert rules is not None
    assert rules.cumulation is not None
    worker = SicknessWorker(
        seniority=SeniorityFact(36, _START, SenioritySource.PAYSLIP),
        week_days=5,
        holidays=_HOLIDAYS,
        disabled=disabled,
    )
    episode = SicknessEpisode("now", started, date(2026, 7, 31))
    return CumulativeTreatment(
        rules, rules.cumulation, episode, (_YEAR_BEFORE,), worker
    )


@pytest.mark.census("chimica-affini-pmi-unionchimica")
@pytest.mark.parametrize(
    ("day", "disabled", "beyond"),
    [
        (_START, True, False),
        (date(2026, 5, 19), True, False),
        (date(2026, 5, 20), True, True),
        (_START, False, True),
    ],
    ids=["first-day", "ninetieth", "ninety-first", "no-disability"],
)
def test_the_ninety_working_days(day: date, disabled: bool, beyond: bool) -> None:
    """The 90 working days past 215 keep the job and pay nothing."""
    treated = _treatment(_START, disabled=disabled).day((day - _START).days + 1, day)

    assert treated.beyond_comporto is beyond
    if not beyond:
        assert (treated.rate, treated.carenza_rate) == (Decimal(0), Decimal(0))


@pytest.mark.parametrize("day", [_LATE, date(2026, 1, 2), date(2026, 2, 2)])
def test_a_comporto_passed_before_2026_is_not_lengthened(day: date) -> None:
    """The day it was passed counts, through the days of rest since.

    2 February 2026 is the 32nd working day past the comporto, 50 calendar
    days after 15 December: 31 days back is 2 January, but it was passed
    in December.
    """
    treated = _treatment(_LATE, disabled=True).day((day - _LATE).days + 1, day)

    assert treated.beyond_comporto is True


def test_an_unstated_disability_is_asked_for() -> None:
    """Past the 215 days the fact decides; past the 305 it does not matter."""
    treatment = _treatment(_START, disabled=None)

    assert cumulation_report(treatment, (_START, _START)).disability_reach
    last = date(2026, 5, 20)
    assert not cumulation_report(treatment, (last, last)).disability_reach
