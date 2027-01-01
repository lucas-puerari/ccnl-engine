"""The share of the expenses, the amount of a level and the last fraction."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.travel.models import (
    CcnlTravelAllowance,
    TravelMealDay,
)
from italian_payroll_engine.working_time.travel.share.models import (
    DayTripAmounts,
    TravelDailyShare,
)
from italian_payroll_engine.working_time.travel.share.rules import (
    day_trip_amount,
    expense_amount,
    last_fraction,
    meal_day_amount,
)

_AMOUNTS = DayTripAmounts(
    whole=Decimal(30), after_month=Decimal(21), reduced=Decimal(12)
)


def _series(amount: str) -> TimeSeries:
    period = ValidityPeriod(
        valid_from=date(2020, 1, 1), valid_until=None, value=Decimal(amount)
    )
    return TimeSeries(periods=(period,))


def _event(**facts: Any) -> TravelAllowanceEvent:  # noqa: ANN401
    return TravelAllowanceEvent(
        event_date=date(2026, 3, 10),
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        **facts,
    )


def _share(**fields: Any) -> TravelDailyShare:  # noqa: ANN401
    return TravelDailyShare(rate=Decimal("0.5"), base="minimum", **fields)


@pytest.mark.parametrize(
    ("day_share", "overnight", "amount"),
    [
        (None, True, "30.00"),
        (None, False, "0"),
        ("0.5", False, "75.00"),
    ],
)
def test_a_share_of_the_documented_expenses(
    day_share: str | None, *, overnight: bool, amount: str
) -> None:
    """20% of 150 with a night; a day without one takes its own share, if any."""
    rules = CcnlTravelAllowance(
        expense_share=Decimal("0.2"),
        day_expense_share=None if day_share is None else Decimal(day_share),
    )
    event = _event(overnight=overnight, documented_expenses=Decimal(150))

    assert expense_amount(event, rules) == Decimal(amount)


def test_the_expenses_are_asked_for_when_a_share_of_them_is_due() -> None:
    """Without them nothing can be computed."""
    rules = CcnlTravelAllowance(expense_share=Decimal("0.2"))

    with pytest.raises(MissingRuleError, match="documented board and lodging"):
        expense_amount(_event(overnight=True), rules)
    shared = CcnlTravelAllowance(daily_share=_share())
    assert expense_amount(_event(), shared) is None


def test_a_meal_day_with_an_overnight_stay_is_refunded_not_paid() -> None:
    """It is a missione."""
    series = _series("2")
    rules = CcnlTravelAllowance(
        meal_day=TravelMealDay(half_day=series, whole_day=series)
    )

    assert meal_day_amount(_event(overnight=True), rules, "ccnl") == Decimal(0)


@pytest.mark.parametrize(
    ("facts", "amount"),
    [
        ({"hours_away": Decimal(12)}, 0),
        ({"hours_away": Decimal("12.5")}, 30),
        ({"hours_away": Decimal(13), "mission_over_month": True}, 21),
        ({"hours_away": Decimal(13), "mission_over_two_months": True}, 12),
        ({"hours_away": Decimal(13), "habitual_travel": True}, 12),
    ],
)
def test_the_amount_of_the_level_by_the_case_of_the_mission(
    facts: dict[str, Any], amount: int
) -> None:
    """Whole, past the first month, reduced; nothing up to 12 hours."""
    share = _share(
        day_trip_levels={"C": _AMOUNTS},
        partial_from_hours=Decimal(12),
        partial_rate=Decimal("0.1"),
    )

    paid = day_trip_amount(_event(overnight=False, **facts), share, "C")

    assert paid == Decimal(amount)


@pytest.mark.parametrize("level", [None, "D"])
def test_a_level_without_amounts_is_read_on_the_share(level: str | None) -> None:
    """So is a mission with an overnight stay."""
    share = _share(day_trip_levels={"C": _AMOUNTS})
    event = _event(overnight=False, hours_away=Decimal(13))

    assert day_trip_amount(event, share, level) is None
    assert day_trip_amount(_event(overnight=True), share, "C") is None


@pytest.mark.parametrize(
    ("threshold", "facts", "whole"),
    [
        ("8", {}, False),
        (None, {"hours_away": Decimal(9)}, False),
        ("8", {"hours_away": Decimal("7.5")}, False),
        ("8", {"hours_away": Decimal(8), "mission_hours": Decimal(25)}, True),
        ("8", {"hours_away": Decimal(8), "mission_hours": Decimal(24)}, False),
    ],
)
def test_the_last_fraction_of_a_long_mission(
    threshold: str | None, facts: dict[str, Any], *, whole: bool
) -> None:
    """Of 8 hours or more, in a mission of more than 24."""
    value = None if threshold is None else Decimal(threshold)
    share = _share(last_fraction_from=value)

    assert last_fraction(_event(**facts), share) is whole


def test_the_last_fraction_needs_the_hours_of_the_mission() -> None:
    """The error names them."""
    share = _share(last_fraction_from=Decimal(8))

    with pytest.raises(MissingRuleError, match="the hours of the whole mission"):
        last_fraction(_event(hours_away=Decimal(9)), share)
