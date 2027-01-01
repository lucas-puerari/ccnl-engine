"""Unionmeccanica-Confapi art. 55: prolonged pay, pay count and disability.

Seniority under 3 years (band 0): comporto breve 180 days with full pay for
60, prolungato 270 with full pay for 90; the days of an illness over 21
days are left out of the pay count up to 60 and paid in full.  One
continuous illness of 300 days from 1 July 2026:

- days 1-60 are left out of the count, so day 150 counts 90 (full pay) and
  day 151 counts 91 (half pay);
- day 270 is within the prolungato, day 271 past it; a worker with a
  certified disability keeps 30 more days (271-300) at 50%.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.comporto.disability.models import (
    DisabilityExtension,
)
from italian_payroll_engine.sickness.cumulation.pay_count.rules import (
    PayCountRules,
    doubled_short_days,
    excluded_pay_days,
)
from italian_payroll_engine.sickness.cumulation.results import cumulation_report
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.integration.cumulation.models import (
        SicknessCumulation,
    )
    from italian_payroll_engine.sickness.integration.models import SicknessRules

_START = date(2026, 7, 1)
_HALF = Decimal("0.5")


def _rules() -> tuple[SicknessRules, SicknessCumulation]:
    work = load_ccnl("metalmeccanico-confapi").work_rules
    assert work is not None
    rules = work.sickness_rules
    assert rules is not None
    assert rules.cumulation is not None
    return rules, rules.cumulation


def _pay_count() -> PayCountRules:
    count = _rules()[1].pay_count
    assert count is not None
    return count


def _ep(
    name: str,
    start: date,
    days: int,
    stays: tuple[tuple[date, date], ...] | None = None,
) -> SicknessEpisode:
    return SicknessEpisode(
        name, start, start + timedelta(days=days - 1), hospital_stays=stays
    )


def _worker(months: int = 12, *, disabled: bool | None = None) -> SicknessWorker:
    return SicknessWorker(
        seniority=SeniorityFact(months, _START, SenioritySource.PAYSLIP),
        disabled=disabled,
    )


def _treatment(
    episode: SicknessEpisode, worker: SicknessWorker, *earlier: SicknessEpisode
) -> CumulativeTreatment:
    rules, cumulation = _rules()
    return CumulativeTreatment(rules, cumulation, episode, earlier, worker)


def _day(treatment: CumulativeTreatment, nth: int) -> tuple[bool, Decimal]:
    day = treatment.episode.started_on + timedelta(days=nth - 1)
    treated = treatment.day(nth, day)
    return treated.beyond_comporto, treated.rate


@pytest.mark.parametrize(
    ("nth", "beyond", "rate"),
    [
        (60, False, Decimal(1)),
        (150, False, Decimal(1)),
        (151, False, _HALF),
        (270, False, _HALF),
        (271, True, _HALF),
    ],
)
def test_one_continuous_illness(nth: int, beyond: bool, rate: Decimal) -> None:
    """Full pay to day 150, half to the prolungato's day 270, then past it."""
    treatment = _treatment(_ep("e", _START, 300), _worker())
    assert _day(treatment, nth) == (beyond, rate)


@pytest.mark.parametrize(
    ("nth", "disabled", "beyond", "rate"),
    [
        (271, True, False, _HALF),
        (300, True, False, _HALF),
        (301, True, True, _HALF),
        (271, False, True, _HALF),
    ],
)
def test_the_disability_days(
    nth: int, disabled: bool, beyond: bool, rate: Decimal
) -> None:
    """Thirty more days at 50% for a disabled worker under 3 years."""
    treatment = _treatment(_ep("e", _START, 320), _worker(disabled=disabled))
    assert _day(treatment, nth) == (beyond, rate)


def test_the_disability_days_grow_with_seniority() -> None:
    """Over 6 years: prolungato 540 days, 60 more: day 600 kept, 601 past."""
    treatment = _treatment(_ep("e", _START, 620), _worker(80, disabled=True))
    assert _day(treatment, 600)[0] is False
    assert _day(treatment, 601)[0] is True


def test_no_disability_days_before_the_renewal() -> None:
    """A comporto passed before 4 June 2026 is not extended."""
    start = date(2025, 6, 1)
    episode = _ep("e", start, 300)
    worker = SicknessWorker(
        seniority=SeniorityFact(12, start, SenioritySource.PAYSLIP), disabled=True
    )
    assert _day(_treatment(episode, worker), 271)[0] is True


def test_an_unstated_disability_is_reported_in_its_days_only() -> None:
    """Day 280 could be kept by a disability, day 260 needs none."""
    treatment = _treatment(_ep("e", _START, 300), _worker())
    within = _START + timedelta(days=259)
    past = _START + timedelta(days=279)
    assert not cumulation_report(treatment, (_START, within)).disability_reach
    assert cumulation_report(treatment, (_START, past)).disability_reach


def test_a_short_history_ends_at_the_comporto_breve() -> None:
    """Four illnesses of 45 days 90 days apart: breve 180, the fifth past it.

    No illness reaches 90 days and the returns pass 60 days, so the
    prolungato is not reached; the illnesses over 21 days leave 60 days out
    of the pay count but all count for the comporto: the fifth illness,
    on day 1 counting 181, is past the comporto.
    """
    earlier = tuple(
        _ep(f"a{i}", _START - timedelta(days=135 * (4 - i)), 45) for i in range(4)
    )
    treatment = _treatment(_ep("e", _START, 5), _worker(), *earlier)
    assert _day(treatment, 1)[0] is True


@pytest.mark.parametrize(
    ("days", "stay", "excluded"),
    [
        (21, None, 0),
        (22, None, 22),
        (15, 10, 0),
        (15, 11, 11),
    ],
)
def test_the_thresholds_of_the_exclusions(
    days: int, stay: int | None, excluded: int
) -> None:
    """An illness over 21 days, a stay over 10: their days, no others."""
    stays = None if stay is None else ((_START, _START + timedelta(days=stay - 1)),)
    episode = _ep("e", _START, days, stays)
    window = (_START - timedelta(days=1000), _START + timedelta(days=100))
    assert len(excluded_pay_days(_pay_count(), (episode,), window, 0)) == excluded


@pytest.mark.parametrize(("months", "excluded"), [(0, 90), (36, 105), (72, 120)])
def test_the_maximum_of_each_kind_and_of_both(months: int, excluded: int) -> None:
    """An illness of 100 days, then a stay of 30 or 40 days.

    Up to 3 years 60 of the illness and 30 of the stay; to 6 years 75 and
    30; over 6 years 90 and then 30 of the stay of 40, at 120 in all.
    """
    illness = _ep("a", date(2025, 1, 1), 100)
    stay_days = 40 if months == 72 else 30
    first = date(2025, 6, 1)
    stay = _ep("b", first, stay_days, ((first, first + timedelta(days=stay_days - 1)),))
    window = (date(2024, 1, 1), date(2026, 12, 31))
    found = excluded_pay_days(_pay_count(), (illness, stay), window, months)
    assert len(found) == excluded
    assert min(found) == date(2025, 1, 1)


@pytest.mark.parametrize(
    ("count", "length", "hospital", "doubled"),
    [
        (7, 3, False, 0),
        (8, 3, False, 3),
        (9, 3, False, 6),
        (8, 6, False, 0),
        (8, 3, True, 0),
    ],
)
def test_the_eighth_short_absence_counts_twice(
    count: int, length: int, hospital: bool, doubled: int
) -> None:
    """From the eighth absence of 5 days or fewer, none with a stay."""
    episodes = [
        _ep(f"s{i}", date(2025, 1, 1) + timedelta(days=30 * i), length)
        for i in range(count)
    ]
    if hospital:
        last = episodes[-1]
        episodes[-1] = _ep(
            "h", last.started_on, length, ((last.started_on, last.started_on),)
        )
    window = (date(2024, 12, 1), date(2026, 1, 1))
    assert doubled_short_days(_pay_count(), episodes, window) == doubled


def test_the_window_cuts_a_short_absence() -> None:
    """The eighth absence of 3 days, the window ending on its second day: 2."""
    episodes = [
        _ep(f"s{i}", date(2025, 1, 1) + timedelta(days=30 * i), 3) for i in range(8)
    ]
    last = episodes[-1].started_on + timedelta(days=1)
    assert doubled_short_days(_pay_count(), episodes, (date(2024, 12, 1), last)) == 2


def test_pay_count_bands_must_start_at_zero() -> None:
    """A first band from 12 months is rejected."""
    data = _pay_count().model_dump()
    data["bands"] = [{"seniority_months_from": 12, "max_days": 60}]
    with pytest.raises(ValueError, match="pay count bands"):
        PayCountRules.model_validate(data)


def test_disability_bands_must_start_at_zero_and_increase() -> None:
    """A first band from 12 months, or two from the same month, are rejected."""
    disability = _rules()[1].disability
    assert disability is not None
    data = disability.model_dump()
    for bands in (
        [{"seniority_months_from": 12, "extra_days": 30}],
        [
            {"seniority_months_from": 0, "extra_days": 30},
            {"seniority_months_from": 0, "extra_days": 45},
        ],
    ):
        with pytest.raises(ValueError, match="disability bands"):
            DisabilityExtension.model_validate({**data, "bands": bands})


@pytest.mark.parametrize(
    ("nth", "rate"), [(60, Decimal(1)), (120, Decimal(1)), (121, _HALF)]
)
def test_an_illness_within_the_breve_keeps_the_ordinary_pay(
    nth: int, rate: Decimal
) -> None:
    """130 days never pass the breve of 180: 60 full-pay days, not 90.

    The 60 days left out of the pay count make day 120 count 60 (full) and
    day 121 count 61 (half).
    """
    treatment = _treatment(_ep("e", _START, 130), _worker())
    assert _day(treatment, nth) == (False, rate)


def test_the_disability_days_of_a_comporto_passed_before_the_renewal() -> None:
    """Over 6 years, passed on 20 May 2026 (day 541): no days added in June."""
    start = date(2024, 11, 26)
    worker = SicknessWorker(
        seniority=SeniorityFact(80, start, SenioritySource.PAYSLIP), disabled=True
    )
    treatment = _treatment(_ep("e", start, 620), worker)
    assert start + timedelta(days=540) == date(2026, 5, 20)
    assert _day(treatment, 560)[0] is True


def test_the_carenza_rate_of_a_disability_day_is_its_rate() -> None:
    """Day 280 of a disabled worker: the carenza rate is the 50% too."""
    treatment = _treatment(_ep("e", _START, 320), _worker(disabled=True))
    day = _START + timedelta(days=279)
    assert treatment.day(280, day).carenza_rate == _HALF


def test_an_unstated_seniority_takes_the_first_band() -> None:
    """Without seniority: prolungato 270, so day 271 is past it."""
    treatment = _treatment(_ep("e", _START, 300), SicknessWorker())
    assert _day(treatment, 270)[0] is False
    assert _day(treatment, 271)[0] is True


def test_a_short_absence_outside_the_window_is_not_ranked() -> None:
    """Nine absences of 3 days, the first outside the window: only 3 doubled."""
    episodes = [
        _ep(f"s{i}", date(2025, 1, 1) + timedelta(days=30 * i), 3) for i in range(9)
    ]
    window = (date(2025, 1, 10), date(2026, 1, 1))
    assert doubled_short_days(_pay_count(), episodes, window) == 3
