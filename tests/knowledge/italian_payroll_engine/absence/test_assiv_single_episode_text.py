"""2013 art. 125, PDF pp. 83-84: 240 days across illnesses, 300 if timely certified.

From 1 January 2026 day 240 is 28 August, day 241 is 29 August,
and day 301 is 28 October. Certification on day 239 preserves the job on
29 August; certification on day 240 cannot extend it. These are calendar
counts, not another 60 paid days: art. 124 stops employer integration at 180.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.cumulation.rules import SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.models import SicknessEpisode

pytestmark = pytest.mark.census("vigilanza-privata-assiv")

_START = date(2026, 1, 1)


def _treatment(
    *,
    certified: int | None,
    past: tuple[SicknessEpisode, ...] = (),
    start: date = _START,
) -> YearTreatment:
    work = load_ccnl("vigilanza-privata-assiv").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    sick = work.sickness_rules
    episode = SicknessEpisode(
        "one",
        start,
        start + timedelta(days=300),
        same_episode_certified_on=(
            None if certified is None else start + timedelta(days=certified - 1)
        ),
    )
    return YearTreatment(sick, episode, past, SicknessWorker(), lambda _: Decimal(0))


def test_a_timely_certificate_extends_job_preservation_not_pay() -> None:
    """Days 241 and 300 are within the certified 300; 301 is outside."""
    timely = _treatment(certified=239)
    ordinary = _treatment(certified=None)
    late = _treatment(certified=240)
    for number in (241, 300):
        day = _START + timedelta(days=number - 1)
        assert not timely.day(number, day).beyond_comporto
        assert ordinary.day(number, day).beyond_comporto
        assert late.day(number, day).beyond_comporto
    end = _START + timedelta(days=300)
    assert timely.day(301, end).beyond_comporto
    assert timely.day(241, _START + timedelta(days=240)).rate == Decimal(0)


def test_a_second_illness_keeps_the_240_day_limit() -> None:
    """Even a timely certificate cannot turn two illnesses into one."""
    another = SicknessEpisode("other", _START, _START)
    assert (
        _treatment(certified=239, past=(another,), start=date(2026, 1, 2)).limit == 240
    )
