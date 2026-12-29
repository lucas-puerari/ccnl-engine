"""The INPS indemnity at two fifths in the hospital stay without dependants.

Bands of the tests: three waiting days, 50% on days 4-20.  In the stay INPS pays
0.4 x 50% = 20%.  A CCNL of the full pay makes up the rest (100%); one whose
integration follows the indemnity keeps the half it owes on the whole one, 20% +
50% = 70%, and 30% is lost.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import SickDaySegment, classify_days
from italian_payroll_engine.sickness.hospital.rules import (
    before_reduction,
    dependants_issue,
    in_hospital,
    paid_share,
)
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory
from italian_payroll_engine.sickness.pay.handlers import EpisodePay

_ONE = Decimal(1)
_SPAN = (date(2026, 3, 2), date(2026, 3, 12))
_STAY = ((date(2026, 3, 3), date(2026, 3, 8)),)
_FULL = SicknessRules(carenza_integration_rate=_ONE, full_pay_integration_rate=_ONE)
_FOLLOWS = _FULL.model_copy(update={"integration_follows_indemnity": True})
_EPISODE = SicknessEpisode("a", *_SPAN, hospital_stays=_STAY, has_dependants=False)


def _rules(ccnl: SicknessRules = _FULL) -> SickPayRules:
    return SickPayRules(inps=load_sick_pay_rates(), inps_cover=True, ccnl=ccnl)


def _segments(
    ccnl: SicknessRules, episode: SicknessEpisode = _EPISODE, **changes: object
) -> list[tuple[int, int, str, str, str]]:
    rules = replace(_rules(ccnl), **changes)  # type: ignore[arg-type]
    found = classify_days(episode, _SPAN, SicknessHistory(), rules)
    return [
        (
            s.first.day,
            s.last.day,
            f"{s.inps_rate:.2f}",
            f"{s.worker_rate:.2f}",
            f"{s.lost:.2f}",
        )
        for s in found
    ]


@pytest.mark.parametrize(
    ("ccnl", "stay"),
    [
        (_FULL, (5, 7, "0.20", "1.00", "0.00")),
        (_FOLLOWS, (5, 7, "0.20", "0.70", "0.30")),
    ],
    ids=["made-up", "lost"],
)
def test_the_days_before_the_discharge_are_reduced(
    ccnl: SicknessRules, stay: tuple[int, int, str, str, str]
) -> None:
    """The waiting days and, from the 8th of the discharge, the others stand."""
    assert _segments(ccnl) == [
        (2, 4, "0.00", "1.00", "0.00"),
        stay,
        (8, 12, "0.50", "1.00", "0.00"),
    ]


def test_a_holiday_the_ccnl_pays_whole_is_made_up() -> None:
    """On the 6th the employer owes the day, whatever INPS pays."""
    segments = _segments(_FOLLOWS, holidays=frozenset({date(2026, 3, 6)}))
    assert (6, 6, "0.20", "1.00", "0.00") in segments


@pytest.mark.parametrize("dependants", [True, None])
def test_the_whole_is_paid_unless_stated_without_dependants(
    dependants: bool | None,
) -> None:
    """Not stated is the whole indemnity, as with dependants."""
    episode = replace(_EPISODE, has_dependants=dependants)
    assert _segments(_FOLLOWS, episode)[1:] == [(5, 12, "0.50", "1.00", "0.00")]


@pytest.mark.parametrize(
    ("ended_on", "until", "expected"),
    [
        (12, None, [3, 4, 5, 6, 7]),
        (8, None, [3, 4, 5, 6, 7]),
        (8, 8, [3, 4, 5, 6, 7]),
        (8, 20, [3, 4, 5, 6, 7, 8]),
        (12, 20, [3, 4, 5, 6, 7]),
    ],
)
def test_a_stay_past_the_days_known_has_no_discharge(
    ended_on: int, until: int | None, expected: list[int]
) -> None:
    """The last day of the stay is in hospital only if the illness goes on."""
    episode = SicknessEpisode(
        "a",
        _SPAN[0],
        date(2026, 3, ended_on),
        hospital_stays=_STAY,
        certified_until=None if until is None else date(2026, 3, until),
    )
    days = [d for d in range(2, 13) if in_hospital(episode, date(2026, 3, d))]
    assert days == expected
    assert not in_hospital(replace(episode, hospital_stays=None), date(2026, 3, 5))


def test_an_illness_denied_or_a_table_without_the_rule_is_not_reduced() -> None:
    """The share is two fifths in the stay and one everywhere else."""
    day, out = date(2026, 3, 5), date(2026, 3, 9)
    rules = _rules()
    bare = replace(rules, inps=rules.inps.model_copy(update={"hospital": None}))
    assert paid_share(rules, _EPISODE, day) == Decimal("0.4")
    assert paid_share(rules, _EPISODE, out) == _ONE
    assert paid_share(bare, _EPISODE, day) == _ONE
    assert paid_share(replace(rules, inps_denied=True), _EPISODE, day) == _ONE


def _pay(*segments: tuple[int, int, str]) -> EpisodePay:
    found = classify_days(_EPISODE, _SPAN, SicknessHistory(), _rules())
    return EpisodePay(
        tuple(
            replace(
                found[1],
                first=date(2026, 3, first),
                last=date(2026, 3, last),
                inps_rate=Decimal(rate),
            )
            for first, last, rate in segments
        ),
        (_ONE,) * len(segments),
    )


def test_the_rates_before_the_reduction_give_back_what_is_lost() -> None:
    """0.20 + 0.30 and 0.70 + 0.30."""
    segment: SickDaySegment = classify_days(
        _EPISODE, _SPAN, SicknessHistory(), _rules(_FOLLOWS)
    )[1]
    whole = before_reduction(segment)
    assert (whole.inps_rate, whole.worker_rate) == (Decimal("0.5"), _ONE)
    assert (whole.first, whole.last) == (segment.first, segment.last)


def test_unstated_dependants_have_a_notice() -> None:
    """It names the fact, does not block, and asks only for days INPS pays."""
    unknown = replace(_EPISODE, has_dependants=None)
    (notice,) = dependants_issue(unknown, _pay((5, 12, "0.5")), _rules())
    assert notice.code == "sickness_dependants_unknown"
    assert notice.message == (
        "sickness episode 'a': INPS pays two fifths of the indemnity in the "
        "hospital stay of a worker without dependants; state has_dependants, the "
        "days are paid in full meanwhile"
    )
    assert notice.status is CalculationStatus.PROVISIONAL
    assert notice.cause is IssueCause.FACT
    assert (notice.fact, notice.capability) == ("has_dependants", "sickness")
    assert not notice.blocks


@pytest.mark.parametrize(
    ("segments", "asked"),
    [
        (((7, 7, "0.5"),), True),
        (((8, 12, "0.5"),), False),
        (((5, 7, "0"),), False),
        (((1, 3, "0.5"),), True),
        (((8, 9, "0.5"), (5, 6, "0.5")), True),
        ((), False),
    ],
)
def test_only_a_paid_day_of_the_stay_asks_for_the_dependants(
    segments: tuple[tuple[int, int, str], ...], asked: bool
) -> None:
    """The stay is from the 3rd to the 8th, the 8th its discharge."""
    unknown = replace(_EPISODE, has_dependants=None)
    assert bool(dependants_issue(unknown, _pay(*segments), _rules())) is asked


@pytest.mark.parametrize("stated", [True, False])
def test_stated_dependants_and_a_table_without_the_rule_ask_nothing(
    stated: bool,
) -> None:
    """Neither has a fact to ask for."""
    pay, rules = _pay((5, 12, "0.5")), _rules()
    assert dependants_issue(replace(_EPISODE, has_dependants=stated), pay, rules) == ()
    bare = replace(rules, inps=rules.inps.model_copy(update={"hospital": None}))
    assert dependants_issue(replace(_EPISODE, has_dependants=None), pay, bare) == ()
