"""Confimi art. 48, Federmeccanica Sez. Quarta Titolo VI art. 2: comporto prolungato.

Up to three years of seniority: comporto breve 183 days, prolungato 274,
over the absences of the three years before the last episode; full pay for
122 days, 80% for the rest of the comporto reached.  The prolungato applies
to one continuous illness (at most one return of 61 days or fewer), to two
illnesses of 91 days or more each, and to a running illness of 91 days or
more.  Every count is read off the calendar.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.comporto.prolonged.models import (
    ProlongedBand,
    ProlongedComporto,
)
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.integration.band.models import (
    SicknessSeniorityBand,
)
from italian_payroll_engine.sickness.integration.cumulation.models import (
    SicknessCumulation,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode

_ONE = Decimal(1)
_PROLONGED = ProlongedComporto(
    bands=(
        ProlongedBand(seniority_months_from=0, comporto_days=274),
        ProlongedBand(seniority_months_from=36, comporto_days=411),
        ProlongedBand(seniority_months_from=72, comporto_days=548),
    ),
    long_illness_days=91,
    single_return_days=61,
)
_CUMULATION = SicknessCumulation(
    window_years=3,
    reduced_integration_rate=Decimal("0.8"),
    bands=(
        SicknessSeniorityBand(
            seniority_months_from=0, full_pay_days=122, comporto_days=183
        ),
        SicknessSeniorityBand(
            seniority_months_from=36, full_pay_days=153, comporto_days=274
        ),
        SicknessSeniorityBand(
            seniority_months_from=72, full_pay_days=214, comporto_days=365
        ),
    ),
    prolonged=_PROLONGED,
)
_RULES = SicknessRules(
    carenza_integration_rate=_ONE,
    full_pay_integration_rate=_ONE,
    net_basis=False,
    cumulation=_CUMULATION,
)
_YOUNG = SicknessWorker(
    seniority=SeniorityFact(12, date(2026, 1, 1), SenioritySource.PAYSLIP)
)


def _ep(name: str, start: date, days: int) -> SicknessEpisode:
    return SicknessEpisode(name, start, start + timedelta(days=days - 1))


def _beyond(episode: SicknessEpisode, nth: int, *earlier: SicknessEpisode) -> bool:
    treatment = CumulativeTreatment(_RULES, _CUMULATION, episode, earlier, _YOUNG)
    day = episode.started_on + timedelta(days=nth - 1)
    return treatment.day(nth, day).beyond_comporto


def test_one_continuous_illness_keeps_the_job_274_days() -> None:
    """Day 274 within the prolungato, day 275 past it, at 80% before."""
    episode = _ep("e", date(2026, 1, 1), 300)
    assert not _beyond(episode, 274)
    assert _beyond(episode, 275)


def test_short_illnesses_end_at_the_comporto_breve() -> None:
    """Ten earlier illnesses of 18 days and a short one: past 183 days."""
    earlier = tuple(
        _ep(f"a{i}", date(2025, 1, 1) + timedelta(days=30 * i), 18) for i in range(10)
    )
    episode = _ep("e", date(2026, 3, 1), 30)
    assert not _beyond(episode, 3, *earlier)
    assert _beyond(episode, 4, *earlier)


def test_two_long_illnesses_reach_the_prolungato() -> None:
    """Two illnesses of 91 days each: the job is kept past 183 days."""
    earlier = (
        _ep("a", date(2024, 1, 1), 91),
        _ep("b", date(2025, 1, 1), 91),
    )
    episode = _ep("e", date(2026, 1, 1), 30)
    assert not _beyond(episode, 30, *earlier)


def test_one_return_of_61_days_keeps_an_illness_continuous() -> None:
    """150 days, back for 61 days, then 50 more: 200 days, within 274.

    Back for 62 days the two illnesses are apart, the running one is short
    and one long illness is not two: day 34 (184 days) is past the breve.
    """
    earlier = (_ep("a", date(2025, 1, 1), 150),)
    start = earlier[0].ended_on + timedelta(days=62)
    assert not _beyond(_ep("e", start, 50), 50, *earlier)
    later = start + timedelta(days=1)
    assert not _beyond(_ep("e", later, 50), 33, *earlier)
    assert _beyond(_ep("e", later, 50), 34, *earlier)


@pytest.mark.parametrize(
    ("months", "days"), [(0, 274), (35, 274), (36, 411), (72, 548), (200, 548)]
)
def test_the_prolungato_by_seniority(months: int, days: int) -> None:
    """274 up to three years, 411 to six, 548 over six."""
    assert _PROLONGED.days_of(months) == days


def test_no_trigger_reads_zero() -> None:
    """Two earlier short illnesses and a short one reach no prolungato."""
    assert _PROLONGED.limit([20, 30], 10, 100, 12) == 0
    assert _PROLONGED.limit([20], 10, 62, 12) == 0
    assert _PROLONGED.limit([20], 10, 61, 12) == 274
    assert _PROLONGED.limit([20, 30], 91, 5, 12) == 274
    assert _PROLONGED.limit([91, 30], 91, 5, 12) == 274
    assert _PROLONGED.limit([], 5, None, 40) == 411
