"""Quotas of a mission, the day by its meal and the amount of a level."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.errors import InvalidInputError, MissingRuleError
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.travel.models import (
    CcnlTravelAllowance,
    TravelMealDay,
)
from italian_payroll_engine.working_time.travel.share.models import (
    DayTripAmounts,
    MissionDayRate,
    MissionQuotas,
    TravelDailyShare,
)
from italian_payroll_engine.working_time.travel.share.rules import (
    day_rate,
    day_trip_amount,
    meal_day_amount,
    mission_quotas,
)

_DAY = date(2026, 3, 10)


def _event(days: int = 1, **facts: object) -> TravelAllowanceEvent:
    return TravelAllowanceEvent(
        event_date=_DAY,
        days=days,
        outside_municipality=True,
        meals_lodging="none",
        **facts,  # type: ignore[arg-type]
    )


def test_a_long_day_rule_alone_needs_the_overnight_stay() -> None:
    """Without a nights floor the long day still depends on the night."""
    quotas = MissionQuotas(
        from_hours=Decimal(12),
        long_day_hours=Decimal(15),
        long_day_quotas=Decimal("1.5"),
    )

    with pytest.raises(MissingRuleError, match="overnight stay") as raised:
        mission_quotas(_event(mission_hours=Decimal(16)), quotas)

    assert (raised.value.as_of, raised.value.feature) == (_DAY, "travel_allowance")


def test_a_day_rate_change_inside_the_block_names_the_days() -> None:
    """Days 5-7 cross the change of day 7: the block is the field to split."""
    share = TravelDailyShare(
        rate=Decimal("0.40"),
        base="minimum",
        day_rates=(MissionDayRate(from_day=7, rate=Decimal("0.25")),),
    )

    with pytest.raises(InvalidInputError, match="split the event") as raised:
        day_rate(_event(3, mission_day=5), share)

    assert raised.value.field == "TravelAllowanceEvent.days"
    assert raised.value.feature == "travel_allowance"


def test_a_meal_day_read_before_it_starts_names_the_ccnl() -> None:
    """The gap of the meal-day amounts carries the ruleset and the feature."""
    period = ValidityPeriod(
        valid_from=date(2027, 1, 1), valid_until=None, value=Decimal(2)
    )
    series = TimeSeries(periods=(period,))
    rules = CcnlTravelAllowance(
        meal_day=TravelMealDay(half_day=series, whole_day=series)
    )

    with pytest.raises(MissingRuleError) as raised:
        meal_day_amount(_event(overnight=False, meals=1), rules, "ccnl-of-the-test")

    assert raised.value.ruleset == "ccnl-of-the-test"
    assert raised.value.feature == "travel_allowance"


_LEVELS = TravelDailyShare(
    rate=Decimal("0.50"),
    base="minimum",
    partial_from_hours=Decimal(12),
    partial_rate=Decimal("0.50"),
    day_trip_levels={
        "D": DayTripAmounts(
            whole=Decimal(30), after_month=Decimal(21), reduced=Decimal(12)
        )
    },
)


@pytest.mark.parametrize(("hours", "amount"), [("12", "0"), ("12.5", "30")])
def test_a_day_trip_of_a_level_is_due_past_the_hours(hours: str, amount: str) -> None:
    """More than 12 hours, not 12 (Unionchimica art. 37)."""
    event = _event(overnight=False, hours_away=Decimal(hours))

    assert day_trip_amount(event, _LEVELS, "D") == Decimal(amount)


def test_a_day_trip_of_a_level_needs_the_overnight_stay() -> None:
    """The table is for the missions without a night away."""
    with pytest.raises(MissingRuleError, match="overnight stay"):
        day_trip_amount(_event(hours_away=Decimal(13)), _LEVELS, "D")
