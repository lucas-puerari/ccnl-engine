"""Quotas of a mission, the day by its meal and the amount of a level."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial
from typing import TYPE_CHECKING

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
    expense_amount,
    last_fraction,
    meal_day_amount,
    mission_quotas,
    short_trip,
)

if TYPE_CHECKING:
    from collections.abc import Callable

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


def _meal_series(amount: int) -> TimeSeries:
    return TimeSeries(
        periods=(
            ValidityPeriod(valid_from=_DAY, valid_until=None, value=Decimal(amount)),
        )
    )


_MEAL_DAY = CcnlTravelAllowance(
    meal_day=TravelMealDay(half_day=_meal_series(12), whole_day=_meal_series(24))
)


@pytest.mark.parametrize(("meals", "amount"), [(0, 12), (1, 24)])
def test_a_meal_away_changes_half_day_pay_to_whole_day_pay(
    meals: int, amount: int
) -> None:
    """Without an overnight stay, the first meal selects the whole-day amount."""
    event = _event(overnight=False, meals=meals)

    assert meal_day_amount(event, _MEAL_DAY, "ccnl") == Decimal(amount)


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


_EXPENSES = CcnlTravelAllowance(
    expense_share=Decimal("0.2"), day_expense_share=Decimal("0.1")
)
_SHORT = TravelDailyShare(
    rate=Decimal("0.20"), base="pay", mission_from_hours=Decimal(24)
)
_HOURLY = TravelDailyShare(
    rate=Decimal("0.20"),
    base="pay",
    day_trip_hour_rate=Decimal("0.15"),
    day_trip_hour_divisor=Decimal(174),
)
_STEPPED = TravelDailyShare(
    rate=Decimal("0.40"),
    base="minimum",
    day_rates=(MissionDayRate(from_day=7, rate=Decimal("0.25")),),
)
_LAST_FRACTION = TravelDailyShare(
    rate=Decimal("0.40"), base="minimum", last_fraction_from=Decimal(8)
)


@pytest.mark.parametrize(
    ("rule", "event", "field", "reason"),
    [
        pytest.param(
            partial(meal_day_amount, rules=_MEAL_DAY, ruleset="ccnl"),
            _event(meals=1),
            "overnight",
            "whether the day has an overnight stay away",
            id="meal-day-overnight",
        ),
        pytest.param(
            partial(meal_day_amount, rules=_MEAL_DAY, ruleset="ccnl"),
            _event(overnight=False),
            "meals",
            "the meals taken away",
            id="meal-day-meals",
        ),
        pytest.param(
            partial(day_trip_amount, share=_LEVELS, level="D"),
            _event(overnight=False),
            "hours_away",
            "the hours of the mission",
            id="day-trip-hours",
        ),
        pytest.param(
            partial(day_trip_amount, share=_LEVELS, level="D"),
            _event(),
            "overnight",
            "whether the mission has an overnight stay",
            id="day-trip-overnight",
        ),
        pytest.param(
            partial(expense_amount, rules=_EXPENSES),
            _event(),
            "overnight",
            "whether the day has an overnight stay away",
            id="expenses-overnight",
        ),
        pytest.param(
            partial(expense_amount, rules=_EXPENSES),
            _event(overnight=True),
            "documented_expenses",
            "the documented board and lodging",
            id="expenses-documented",
        ),
        pytest.param(
            partial(short_trip, share=_SHORT, monthly=Decimal(1740)),
            _event(),
            "mission_hours",
            "the hours of the whole mission",
            id="contractual-day",
        ),
        pytest.param(
            partial(short_trip, share=_HOURLY, monthly=Decimal(1740)),
            _event(),
            "overnight",
            "whether the day has an overnight stay away",
            id="hourly-day-overnight",
        ),
        pytest.param(
            partial(short_trip, share=_HOURLY, monthly=Decimal(1740)),
            _event(overnight=False),
            "worked_hours",
            "the hours worked on the day trip",
            id="hourly-day-hours",
        ),
        pytest.param(
            partial(day_rate, share=_STEPPED),
            _event(),
            "mission_day",
            "the day of the mission the block starts on",
            id="day-rate",
        ),
        pytest.param(
            partial(last_fraction, share=_LAST_FRACTION),
            _event(hours_away=Decimal(8)),
            "mission_hours",
            "the hours of the whole mission",
            id="last-fraction",
        ),
    ],
)
def test_a_missing_day_allowance_fact_names_what_to_supply(
    rule: Callable[[TravelAllowanceEvent], object],
    event: TravelAllowanceEvent,
    field: str,
    reason: str,
) -> None:
    """An incomplete day names the fact needed to choose the allowance."""
    with pytest.raises(MissingRuleError) as raised:
        rule(event)

    assert raised.value.detail == (
        f"the CCNL diaria depends on {reason}, and the event does not state it"
    )
    assert raised.value.remediation == f"Pass TravelAllowanceEvent.{field}."
