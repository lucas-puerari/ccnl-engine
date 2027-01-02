"""The town rate, the parts of a mission day and the whole mission."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.travel.mission.models import (
    MissionDiaria,
    TownRate,
)
from italian_payroll_engine.working_time.travel.mission.rules import (
    mission_daily,
    mission_share,
)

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


@pytest.mark.parametrize(("population", "amount"), [(None, "30"), (1, "40")])
def test_an_unstated_population_reaches_no_floor(
    population: int | None, amount: str
) -> None:
    """Even the lowest floor, one inhabitant, needs the town to be stated."""
    rule = MissionDiaria(
        larger_town_rates=(TownRate(population_from=1, amount=Decimal(40)),)
    )
    event = _event(destination_population=population)

    assert mission_daily(event, rule, Decimal(30)) == Decimal(amount)


def test_half_of_the_day_parts_stated_is_a_missing_fact() -> None:
    """Meals without the overnight stay cannot be turned into thirds."""
    with pytest.raises(MissingRuleError, match="both meals and overnight") as raised:
        mission_daily(_event(meals=1), _TOWNS, Decimal(30))

    assert (raised.value.as_of, raised.value.feature) == (_DAY, "travel_allowance")


@pytest.mark.parametrize(
    ("hours", "days", "daily"),
    [
        pytest.param("23.5", 1, "9.60", id="under-a-day"),
        pytest.param("24", 1, "9.60", id="a-day"),
        pytest.param("24.49", 1, "9.60", id="fraction-dropped"),
        pytest.param("24.5", 1, "10.00", id="half-hour-is-a-whole-one"),
        pytest.param("30", 1, "12.00", id="six-hours-left"),
        pytest.param("48", 2, "9.60", id="two-days"),
        pytest.param("20", 2, "4.80", id="one-mission-on-two-dates"),
    ],
)
def test_each_day_takes_its_part_of_the_whole_mission(
    hours: str, days: int, daily: str
) -> None:
    """9.60 for 24 hours is 0.40 an hour: 25 are 10.00, 30 are 12.00."""
    event = replace(_event(), days=days)

    paid = mission_share(event, Decimal(hours), Decimal(24), Decimal("9.60"))

    assert paid == Decimal(daily)


def test_the_days_of_a_mission_give_its_allowance_back() -> None:
    """25 hours at 0.40 are 10.00 over three dates, a part that is not rounded."""
    event = replace(_event(), days=3)

    daily = mission_share(event, Decimal(25), Decimal(24), Decimal("9.60"))

    assert daily != money(daily)
    assert money(daily * 3) == Decimal("10.00")


def test_the_allowance_of_a_long_mission_is_rounded_once() -> None:
    """10.00 a day of 24 hours: 25 hours are 10.4166, paid 10.42."""
    assert mission_share(_event(), Decimal(25), Decimal(24), Decimal(10)) == Decimal(
        "10.42"
    )
