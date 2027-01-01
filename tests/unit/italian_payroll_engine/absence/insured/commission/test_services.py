"""The days away that hold no commissions, one condition at a time."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from unittest.mock import Mock

import pytest

from italian_payroll_engine.absence.insured.commission import services
from italian_payroll_engine.absence.insured.commission.services import _holds
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.pay.handlers import EpisodePay
from tests.unit.italian_payroll_engine.sickness.pay.test_episode_parts import (
    _terms as sickness_terms,
)

pytestmark = pytest.mark.census("commercio-confcommercio")
_DAY = date(2026, 3, 2)


@pytest.mark.parametrize(
    ("kind", "rates", "own", "excluded", "base", "held"),
    [
        (SickDayKind.CARENZA, "0 1", None, False, None, True),
        (SickDayKind.CARENZA, "0 0", None, False, "70", False),
        (SickDayKind.INDEMNIFIED, "0.5 0.75", None, False, None, True),
        (SickDayKind.INDEMNIFIED, "0.5 0.5", None, False, None, False),
        (SickDayKind.INDEMNIFIED, "0.5 0.5", None, False, "70", True),
        (SickDayKind.INDEMNIFIED, "0.5 0.75", "0.25", False, None, False),
        (SickDayKind.INDEMNIFIED, "0.5 1", None, True, None, False),
        (SickDayKind.INDEMNIFIED, "0.5 1", None, True, "70", True),
        (SickDayKind.BEYOND_COMPORTO, "0.5 0.5", None, False, None, False),
        (SickDayKind.BEYOND_COMPORTO, "0 0", None, False, "70", False),
        (SickDayKind.BEYOND_COMPORTO, "0.67 0.67", None, False, "70", True),
        (SickDayKind.FIXED_TERM_LIMIT, "0 0", None, False, "70", False),
    ],
)
def test_what_a_sick_day_holds(
    kind: SickDayKind,
    rates: str,
    own: str | None,
    excluded: bool,
    base: str | None,
    held: bool,
) -> None:
    """The employer pays a part of it, or INPS on a base."""
    inps, worker = (Decimal(rate) for rate in rates.split())
    segment = SickDaySegment(
        _DAY,
        _DAY,
        1,
        kind,
        inps,
        worker,
        ccnl_rate=None if own is None else Decimal(own),
    )
    stated = None if base is None else Decimal(base)

    assert _holds(segment, excluded=excluded, base=stated) is held


@pytest.mark.parametrize("employer_excluded", [True, False])
def test_sick_pay_retains_a_stated_base_even_when_employer_pay_is_excluded(
    *, employer_excluded: bool
) -> None:
    """The stated INPS daily base of EUR 70 holds commissions on the last day."""
    next_day, last = date(2026, 3, 3), date(2026, 3, 4)
    carenza = SickDaySegment(
        _DAY, next_day, 1, SickDayKind.CARENZA, Decimal(0), Decimal(1)
    )
    paid = SickDaySegment(
        last, last, 3, SickDayKind.INDEMNIFIED, Decimal("0.5"), Decimal("0.5")
    )
    pay = EpisodePay((carenza, paid), (Decimal(2), Decimal(1)), inps_base=Decimal(70))
    assert tuple(services._unheld(pay, excluded=employer_excluded)) == (
        (_DAY, next_day) if employer_excluded else ()
    )


def test_episode_without_pay_is_carried_before_the_next_episode(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The next episode sees the earlier one even though it posted nothing."""
    later = date(2026, 3, 6)
    first = SicknessEpisode("early", _DAY, _DAY)
    second = SicknessEpisode("late", later, later)
    original = replace(sickness_terms(excluded=True), apprentice=False)
    paid = SickDaySegment(later, later, 1, SickDayKind.CARENZA, Decimal(0), Decimal(1))
    pay = EpisodePay((paid,), (Decimal(1),))
    cure = Mock(side_effect=lambda terms, _episode: terms)
    monkeypatch.setattr(services, "cure_terms", cure)
    monkeypatch.setattr(
        services, "episode_span", Mock(side_effect=[(_DAY, _DAY), (later, later)])
    )
    monkeypatch.setattr(services, "episode_pay", Mock(side_effect=[None, pay]))
    assert tuple(services._sick_days((first, second), original)) == ()
    (held,) = cure.call_args_list[1].args[0].history.episodes
    assert (held.episode_id, held.ended_on, held.certified_until) == (
        "early",
        _DAY,
        _DAY,
    )
