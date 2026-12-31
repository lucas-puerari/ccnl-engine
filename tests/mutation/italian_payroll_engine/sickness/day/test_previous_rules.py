"""Replaying insurer days preserves only the relevant relapse chain."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import Mock, call

from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.previous.rules import used_before
from italian_payroll_engine.sickness.day.rules import SickDayKind, _Day
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.integration.models import SicknessRules
from italian_payroll_engine.sickness.models import SicknessEpisode, SicknessHistory

if TYPE_CHECKING:
    from collections.abc import Iterator

    from italian_payroll_engine.sickness.day.annual.rules import InpsDays


def _jan(day: int) -> date:
    return date(2026, 1, day)


def _walk(
    episode: SicknessEpisode,
    span: tuple[date, date],
    history: SicknessHistory,
    rules: SickPayRules,
    inps: InpsDays,
    *,
    chain_days: int | None = None,
) -> Iterator[tuple[date, int, _Day]]:
    for i in range((span[1] - span[0]).days + 1):
        day = span[0] + timedelta(days=i)
        inps.take(day, 180)
        yield day, i + 1, _Day(SickDayKind.INDEMNIFIED, Decimal(".5"), Decimal(".5"))


def test_earlier_sickness_uses_the_known_chain_and_skips_retention_only_injury() -> (
    None
):
    """The chain is 2 + 3 + 4; 1 unrelated + 2 + 3 + 2 current = 8 replayed."""
    injury = SicknessEpisode("work-injury:previous", _jan(1), _jan(3))
    root = SicknessEpisode("root", _jan(5), _jan(6))
    other = SicknessEpisode("other", _jan(8), _jan(8))
    parent = SicknessEpisode("parent", _jan(10), _jan(12), relapse_of="root")
    event = SicknessEpisode("current", _jan(20), _jan(23), relapse_of="parent")
    history = SicknessHistory((injury, root, other, parent))
    rules = SickPayRules(
        load_sick_pay_rates(),
        True,
        SicknessRules(
            carenza_integration_rate=Decimal(0), full_pay_integration_rate=Decimal(1)
        ),
    )
    walker = Mock(side_effect=_walk)
    counter = used_before(event, _jan(22), history, rules, walker)
    assert counter.used == {2026: 8}
    assert walker.call_args_list == [
        call(root, (_jan(5), _jan(6)), history, rules, counter, chain_days=9),
        call(other, (_jan(8), _jan(8)), history, rules, counter, chain_days=None),
        call(parent, (_jan(10), _jan(12)), history, rules, counter, chain_days=9),
        call(event, (_jan(20), _jan(21)), history, rules, counter),
    ]
