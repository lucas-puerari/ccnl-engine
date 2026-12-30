"""Hand-computed G34 points 6 and 10 on a EUR 100 contractual daily wage.

Point 6 leaves out of both counts the certified continuous convalescence
after a hospital stay, up to 120 days (each convalescence, the days past
them counted).  After 182 ordinary days, a 2-day stay and a 130-day
convalescence: the 120th convalescence day is still count 182, the 121st
count 183 (EUR 100), the 122nd count 184 (EUR 50).

Point 10 raises both limits by 30% for an attested disability: full pay
ceil(183 x 1.3) = 238 days, comporto ceil(365 x 1.3) = 475 days.
"""

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.sickness.cumulation.rules import CumulativeTreatment
from italian_payroll_engine.sickness.integration.cumulation.models import (
    SicknessCumulation,
)
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SeriousIllnessKind, SicknessEpisode

_START = date(2025, 1, 1)
_FIRST = _START + timedelta(days=182)
_STAY = (_FIRST, _FIRST + timedelta(days=1))
_RECOVERY = _FIRST + timedelta(days=2)
_DISABILITY = SeriousIllnessKind.ATTESTED_DISABILITY


def _rules() -> tuple[SicknessRules, SicknessCumulation]:
    agreement = load_ccnl("trasporto-aereo-assaeroporti")
    assert agreement.work_rules is not None
    rules = agreement.work_rules.sickness_rules
    assert rules is not None
    assert rules.cumulation is not None
    return rules, rules.cumulation


def _treatment(
    convalescence: tuple[tuple[date, date], ...] | None,
) -> CumulativeTreatment:
    rules, cumulation = _rules()
    earlier = (SicknessEpisode("prior", _START, _START + timedelta(days=181)),)
    episode = SicknessEpisode(
        "stay-and-recovery",
        _FIRST,
        _RECOVERY + timedelta(days=129),
        hospital_stays=(_STAY,),
        convalescence=convalescence,
    )
    return CumulativeTreatment(rules, cumulation, episode, earlier)


@pytest.mark.parametrize(
    ("nth", "count", "pay"),
    [(1, 182, 100), (120, 182, 100), (121, 183, 100), (122, 184, 50)],
)
def test_the_convalescence_is_left_out_up_to_120_days(
    nth: int, count: int, pay: int
) -> None:
    """The nth convalescence day: its count and its pay."""
    recovery = ((_RECOVERY, _RECOVERY + timedelta(days=129)),)
    treatment = _treatment(recovery)
    day = _RECOVERY + timedelta(days=nth - 1)
    assert treatment.window_days(day) == count
    assert treatment.day(nth + 2, day).rate * Decimal(100) == Decimal(pay)


def test_an_unstated_convalescence_counts() -> None:
    """Without it, the first convalescence day is count 183, the second 184."""
    treatment = _treatment(None)
    assert treatment.window_days(_RECOVERY + timedelta(days=1)) == 184


@pytest.mark.census("trasporto-aereo-assaeroporti")
def test_an_attested_disability_raises_both_limits() -> None:
    """Day 238 at full pay and day 475 kept; ordinary 50% and past comporto."""
    rules, cumulation = _rules()
    for prior, limit, rate in ((237, 238, 100), (474, 475, 50)):
        earlier = (
            SicknessEpisode("prior", _START, _START + timedelta(days=prior - 1)),
        )
        day = _START + timedelta(days=prior)
        episode = SicknessEpisode("d", day, day, serious_illness_kind=_DISABILITY)
        treatment = CumulativeTreatment(rules, cumulation, episode, earlier)
        assert (treatment.full_pay_limit(), treatment.comporto_limit()) == (238, 475)
        result = treatment.day(1, day)
        assert result.rate * Decimal(100) == Decimal(rate)
        assert not result.beyond_comporto
        assert treatment.comporto_count(day) == limit
        ordinary = CumulativeTreatment(
            rules, cumulation, SicknessEpisode("o", day, day), earlier
        ).day(1, day)
        assert ordinary.rate * Decimal(100) == Decimal(50)
        assert ordinary.beyond_comporto is (prior == 474)
    late = _START + timedelta(days=475)
    earlier = (SicknessEpisode("prior", _START, _START + timedelta(days=474)),)
    episode = SicknessEpisode("d", late, late, serious_illness_kind=_DISABILITY)
    assert (
        CumulativeTreatment(rules, cumulation, episode, earlier)
        .day(1, late)
        .beyond_comporto
    )


def test_no_increase_without_the_rule() -> None:
    """A CCNL without the increase keeps the band's limits."""
    rules, cumulation = _rules()
    plain = cumulation.model_copy(update={"disability_increase": None})
    episode = SicknessEpisode("d", _START, _START, serious_illness_kind=_DISABILITY)
    treatment = CumulativeTreatment(rules, plain, episode, ())
    assert (treatment.full_pay_limit(), treatment.comporto_limit()) == (183, 365)


def test_the_episode_cut_keeps_the_convalescence_up_to_the_day() -> None:
    """A run cut on day 10 of the convalescence sees ten of its days."""
    end = _RECOVERY + timedelta(days=129)
    episode = SicknessEpisode(
        "e", _FIRST, end, hospital_stays=(_STAY,), convalescence=((_RECOVERY, end),)
    )
    cut = episode.through(_RECOVERY + timedelta(days=9))
    assert cut.convalescence == ((_RECOVERY, _RECOVERY + timedelta(days=9)),)
    assert episode.through(_FIRST).convalescence == ()
    assert SicknessEpisode("n", _FIRST, end).through(_FIRST).convalescence is None


@pytest.mark.parametrize(
    ("span", "match"),
    [
        ((_RECOVERY + timedelta(days=1), _RECOVERY + timedelta(days=5)), "day after"),
        ((_RECOVERY, _RECOVERY + timedelta(days=200)), "within the episode"),
        ((_RECOVERY, "x"), "convalescence"),
    ],
    ids=["not-after-a-stay", "past-the-episode", "not-a-date"],
)
def test_a_convalescence_must_follow_a_stay(
    span: tuple[date, date], match: str
) -> None:
    """It starts the day after a stated stay ends and lies within the episode."""
    with pytest.raises(InvalidInputError, match=match):
        SicknessEpisode(
            "e",
            _FIRST,
            _RECOVERY + timedelta(days=129),
            hospital_stays=(_STAY,),
            convalescence=(span,),
        )
