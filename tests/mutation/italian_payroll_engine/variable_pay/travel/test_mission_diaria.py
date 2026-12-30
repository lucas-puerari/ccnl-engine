"""Direct checks of destination bands and partial daily mission rates."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.working_time.travel.mission.models import (
    MissionDiaria,
    TownRate,
)
from italian_payroll_engine.working_time.travel.mission.rules import mission_daily

_BASE = Decimal("79.40")
_RULE = MissionDiaria(
    larger_town_rates=(TownRate(population_from=200001, amount=Decimal("87.34")),),
    two_thirds_after_hours=Decimal(10),
)


@pytest.mark.parametrize(
    ("population", "meals", "night", "hours", "relocation", "expected"),
    [
        (200000, None, None, "10", False, "79.40"),
        (200001, None, None, "10", False, "87.34"),
        (200001, 1, False, "10", True, "87.34"),
        (200001, 1, False, "10", False, "29.11"),
        (200001, 0, False, "11", False, "58.23"),
        (200001, 1, True, "10", False, "58.23"),
        (None, 2, True, "11", False, "79.40"),
    ],
)
def test_mission_daily_selects_and_prorates_the_rate(
    population: int | None,
    meals: int | None,
    night: bool | None,
    hours: str,
    relocation: bool,
    expected: str,
) -> None:
    """One town day pays its rate or the exact thirds rounded once."""
    event = TravelAllowanceEvent(
        date(2026, 3, 10),
        1,
        outside_municipality=True,
        meals_lodging="none",
        meals=meals,
        overnight=night,
        hours_away=Decimal(hours),
        relocation=relocation,
        destination_population=population,
    )
    assert mission_daily(event, None, _BASE) == _BASE
    assert mission_daily(event, _RULE, _BASE) == Decimal(expected)


@pytest.mark.parametrize(("meals", "night"), [(1, None), (None, True)])
def test_a_single_stated_component_cannot_determine_the_parts(
    meals: int | None, night: bool | None
) -> None:
    """A meal count without the overnight fact or vice versa is incomplete."""
    event = TravelAllowanceEvent(
        date(2026, 3, 10), 1, True, "none", meals=meals, overnight=night
    )
    with pytest.raises(MissingRuleError, match="state both meals and overnight"):
        mission_daily(event, _RULE, _BASE)


def test_the_floor_only_applies_when_the_agreement_states_it() -> None:
    """Without a contractual floor, one overnight is one third at any duration."""
    event = TravelAllowanceEvent(
        date(2026, 3, 10), 1, True, "none", meals=0, overnight=True
    )
    assert mission_daily(event, MissionDiaria(), _BASE) == Decimal("26.47")
    assert mission_daily(event, _RULE, _BASE) == Decimal("26.47")
