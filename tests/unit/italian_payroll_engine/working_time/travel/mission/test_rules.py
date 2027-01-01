"""The town rate and the parts of a mission day."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.travel.mission.models import (
    MissionDiaria,
    TownRate,
)
from italian_payroll_engine.working_time.travel.mission.rules import mission_daily

_DAY = date(2026, 3, 10)
_TOWNS = MissionDiaria(
    larger_town_rates=(
        TownRate(population_from=200_000, amount=Decimal(40)),
        TownRate(population_from=800_000, amount=Decimal(45)),
    )
)


def _event(**facts: object) -> TravelAllowanceEvent:
    return TravelAllowanceEvent(
        event_date=_DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        **facts,  # type: ignore[arg-type]
    )


@pytest.mark.parametrize(
    ("population", "amount"),
    [(199_999, "30"), (200_000, "40"), (800_000, "45"), (1_000_000, "45")],
)
def test_the_rate_of_the_largest_town_floor_reached(
    population: int, amount: str
) -> None:
    """Of the floors the destination reaches, the highest sets the rate."""
    event = _event(destination_population=population)

    assert mission_daily(event, _TOWNS, Decimal(30)) == Decimal(amount)


def test_half_of_the_day_parts_stated_is_a_missing_fact() -> None:
    """Meals without the overnight stay cannot be turned into thirds."""
    with pytest.raises(MissingRuleError, match="both meals and overnight") as raised:
        mission_daily(_event(meals=1), _TOWNS, Decimal(30))

    assert (raised.value.as_of, raised.value.feature) == (_DAY, "travel_allowance")
