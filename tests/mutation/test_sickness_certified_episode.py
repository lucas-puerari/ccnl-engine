"""Boundary mutations of the optional certified single-episode comporto."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.cumulation.rules import SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode

_START = date(2026, 1, 1)


def _limit(
    certified: int | None, *, extension: int | None = 300, unrelated: bool = False
) -> int:
    earlier = (SicknessEpisode("other", _START, _START),) if unrelated else ()
    start = _START + timedelta(days=bool(unrelated))
    episode = SicknessEpisode(
        "illness",
        start,
        start + timedelta(days=300),
        same_episode_certified_on=(
            None if certified is None else start + timedelta(days=certified - 1)
        ),
    )
    rules = SicknessRules(
        carenza_integration_rate=Decimal(1),
        full_pay_integration_rate=Decimal(1),
        max_duration_days=240,
        single_episode_comporto_days=extension,
        comporto_calendar_year=True,
    )
    treatment = YearTreatment(
        rules, episode, earlier, SicknessWorker(), lambda _: Decimal(0)
    )
    return treatment.limit


def test_certificate_timing_and_unrelated_illness() -> None:
    """Only a timely certified single illness extends the calendar-year count."""
    assert _limit(239) == 300
    assert _limit(240) == 240
    assert _limit(None) == 240
    assert _limit(239, extension=None) == 240
    assert _limit(239, unrelated=True) == 240
    assert _limit(302) == 240


@pytest.mark.parametrize(
    "agreement",
    [
        "vigilanza-privata-assiv-sf",
        "vigilanza-privata-federdat-gpg",
        "vigilanza-privata-federdat-sf",
    ],
)
@pytest.mark.parametrize("certified", [239, 240, None])
@pytest.mark.parametrize("day", [240, 241, 300, 301])
def test_signed_comporto_boundaries(
    agreement: str, certified: int | None, day: int
) -> None:
    """The signed certificate deadline extends job protection, not pay."""
    work = load_ccnl(agreement).work_rules
    assert work is not None
    rules = work.sickness_rules
    assert rules is not None
    episode = SicknessEpisode(
        "illness",
        _START,
        _START + timedelta(days=300),
        same_episode_certified_on=(
            None if certified is None else _START + timedelta(days=certified - 1)
        ),
    )
    treatment = YearTreatment(
        rules, episode, (), SicknessWorker(), lambda _: Decimal(0)
    )
    result = treatment.day(day, _START + timedelta(days=day - 1))
    assert result.beyond_comporto is (day > (300 if certified == 239 else 240))
    assert result.rate == Decimal(0)
