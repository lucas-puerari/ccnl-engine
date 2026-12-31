"""Pay-only counting supports independent and shared exclusion limits."""

from __future__ import annotations

from datetime import date, timedelta

from italian_payroll_engine.sickness.cumulation.pay_count.rules import (
    PayCountBand,
    PayCountRules,
    doubled_short_days,
    excluded_pay_days,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

_FIRST = date(2026, 1, 1)


def _day(offset: int) -> date:
    """Shift the first day of the scenario.

    Returns:
        The date ``offset`` calendar days after the first day.
    """
    return _FIRST + timedelta(days=offset)


def test_ordinary_stays_and_long_illnesses_share_a_cap_with_therapy() -> None:
    """Take 60 hospital or therapy dates and only 30 more illness dates."""
    rule = PayCountRules(
        hospital_more_than_days=0,
        illness_more_than_days=15,
        certified_treatment=True,
        bands=(PayCountBand(seniority_months_from=0, max_days=60),),
        total_max_days=90,
    )
    stay = SicknessEpisode(
        "stay",
        _FIRST,
        _day(58),
        hospital_stays=((_FIRST, _day(58)),),
        excluded_comporto_days=(_day(58),),
    )
    therapy = SicknessEpisode(
        "therapy", _day(61), _day(61), excluded_comporto_days=(_day(61),)
    )
    illness = SicknessEpisode("long", _day(70), _day(131))
    episodes = (stay, therapy, illness)
    left = excluded_pay_days(rule, episodes, (_FIRST, _day(131)), 0)
    assert left == frozenset(_day(n) for n in (*range(59), 61, *range(70, 100)))
    assert doubled_short_days(rule, episodes, (_FIRST, _day(131))) == 0


def test_therapy_only_ignores_ordinary_stays_and_dates_outside_window() -> None:
    """Certified treatment alone qualifies, limited to dates in the window."""
    rule = PayCountRules(
        certified_treatment=True,
        bands=(PayCountBand(seniority_months_from=0, max_days=60),),
        total_max_days=60,
    )
    episode = SicknessEpisode(
        "s",
        _FIRST,
        _day(68),
        hospital_stays=((_day(1), _day(68)),),
        excluded_comporto_days=tuple(_day(n) for n in range(65)),
    )
    assert excluded_pay_days(rule, (episode,), (_day(2), _day(63)), 0) == frozenset(
        _day(n) for n in range(2, 62)
    )
    without_therapy = rule.model_copy(update={"certified_treatment": False})
    assert not excluded_pay_days(without_therapy, (episode,), (_FIRST, _day(68)), 0)


def test_stay_must_exceed_the_threshold() -> None:
    """A stay of one day is not longer than one day."""
    rule = PayCountRules(
        hospital_more_than_days=1,
        bands=(PayCountBand(seniority_months_from=0, max_days=60),),
        total_max_days=60,
    )
    episode = SicknessEpisode("s", _FIRST, _FIRST, hospital_stays=((_FIRST, _FIRST),))
    assert not excluded_pay_days(rule, (episode,), (_FIRST, _FIRST), 0)
