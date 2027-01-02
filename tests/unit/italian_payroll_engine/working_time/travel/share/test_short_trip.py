"""Legno-lapidei artigianato arts. 48 and 48 bis: day trips and short missions.

Legno: a trasferta that ends within the day pays 15% of the hourly pay for
each hour worked.  Lapidei: no diaria up to 24 hours of mission, then 20%
for every day of it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.travel.rules import share_amount
from italian_payroll_engine.working_time.travel.share.models import TravelDailyShare
from italian_payroll_engine.working_time.travel.share.rules import short_trip

_MONTHLY = Decimal("1740.00")
_LEGNO = TravelDailyShare(
    rate=Decimal("0.20"),
    base="pay",
    divisor=Decimal(26),
    day_trip_hour_rate=Decimal("0.15"),
    day_trip_hour_divisor=Decimal(174),
)
_LAPIDEI = TravelDailyShare(
    rate=Decimal("0.20"), base="pay", mission_from_hours=Decimal(24)
)


def _event(**facts: object) -> TravelAllowanceEvent:
    return TravelAllowanceEvent(
        event_date=date(2026, 3, 10),
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        **facts,  # type: ignore[arg-type]
    )


def test_a_day_trip_pays_the_hours_worked() -> None:
    """15% of 10.00 an hour for 8 hours."""
    event = _event(overnight=False, worked_hours=Decimal(8))
    assert short_trip(event, _LEGNO, _MONTHLY) == Decimal("12.00")
    assert share_amount(event, _LEGNO, _MONTHLY) == Decimal("12.00")


@pytest.mark.parametrize(
    ("hours", "amount"), [("9.73", "7.30"), ("9.74", "7.31"), ("9.75", "7.31")]
)
def test_the_short_trip_share_is_not_rounded_before_its_discount(
    hours: str, amount: str
) -> None:
    """At 15% of EUR 10 an hour, half off leaves EUR 0.75 per hour."""
    event = _event(overnight=False, worked_hours=Decimal(hours))
    discount = Decimal("0.5")

    share = _LEGNO.model_copy(update={"discount_before_rounding": True})
    assert share_amount(event, share, _MONTHLY, discount=discount) == Decimal(amount)


def test_a_day_with_an_overnight_stay_takes_the_diaria() -> None:
    """20% of 1740 over 26."""
    event = _event(overnight=True)
    assert short_trip(event, _LEGNO, _MONTHLY) is None
    assert share_amount(event, _LEGNO, _MONTHLY) == Decimal("13.38")


@pytest.mark.parametrize(
    ("facts", "field"),
    [({}, "overnight stay"), ({"overnight": False}, "hours worked")],
)
def test_a_day_trip_needs_its_facts(facts: dict[str, object], field: str) -> None:
    """The event states whether it is a day trip and the hours worked."""
    with pytest.raises(MissingRuleError, match=field):
        short_trip(_event(**facts), _LEGNO, _MONTHLY)


@pytest.mark.parametrize(("hours", "amount"), [("24", "0"), ("30", "13.38")])
def test_the_lapidei_pay_past_24_hours(hours: str, amount: str) -> None:
    """Nothing up to 24 hours; the diaria of the day after them."""
    event = _event(mission_hours=Decimal(hours))
    assert share_amount(event, _LAPIDEI, _MONTHLY) == Decimal(amount)


def test_the_lapidei_need_the_mission_hours() -> None:
    """A mission that does not state its hours is rejected."""
    with pytest.raises(MissingRuleError, match="hours of the whole mission"):
        short_trip(_event(), _LAPIDEI, _MONTHLY)


@pytest.mark.parametrize(
    ("monthly", "expected"),
    [("1943.49", "19.43"), ("1943.50", "19.44"), ("1943.51", "19.44")],
)
def test_the_full_day_share_is_discounted_before_its_rounding(
    monthly: str, expected: str
) -> None:
    """Half of 20% over ten days, around the exact half cent 19.435."""
    share = TravelDailyShare(
        rate=Decimal("0.20"),
        base="pay",
        divisor=Decimal(10),
        discount_before_rounding=True,
    )

    assert share_amount(_event(), share, Decimal(monthly), discount=Decimal("0.5")) == (
        Decimal(expected)
    )


def test_existing_rules_can_still_discount_the_rounded_daily_share() -> None:
    """19.4349 rounds down; the old two-stage calculation instead pays 19.44."""
    share = TravelDailyShare(rate=Decimal("0.20"), base="pay", divisor=Decimal(10))

    assert share_amount(
        _event(), share, Decimal("1943.49"), discount=Decimal("0.5")
    ) == Decimal("19.44")


def test_a_share_without_the_rules_pays_the_diaria() -> None:
    """No hours threshold and no day-trip share."""
    share = TravelDailyShare(rate=Decimal("0.20"), base="pay")
    assert short_trip(_event(), share, _MONTHLY) is None


def test_the_hourly_share_needs_its_divisor() -> None:
    """A rate without a divisor is rejected."""
    with pytest.raises(ValueError, match="day trip"):
        TravelDailyShare(
            rate=Decimal("0.20"), base="pay", day_trip_hour_rate=Decimal("0.15")
        )


@pytest.mark.parametrize(
    ("rota", "hours", "pay"),
    [
        (None, None, "20.08"),
        (None, "6.99", "0"),
        (None, "7", "0"),
        (None, "7.01", "20.08"),
        ("6+1+1", "7.24", "0"),
        ("6+1+1", "7.25", "0"),
        ("6+1+1", "7.26", "20.08"),
        ("5+2", "7.99", "0"),
        ("5+2", "8", "0"),
        ("5+2", "8.01", "20.08"),
        ("5+1", "24", "20.08"),
        ("5+1", "24.01", "20.08"),
    ],
)
def test_mission_must_exceed_the_contractual_day(
    rota: str | None, hours: str | None, pay: str
) -> None:
    """The diaria is 30% of 1740 / 26, also the fallback without duration."""
    share = TravelDailyShare(
        rate=Decimal("0.30"),
        base="normal",
        divisor=Decimal(26),
        mission_from_hours=Decimal(7),
        mission_from_hours_by_rota={"6+1+1": Decimal("7.25"), "5+2": Decimal(8)},
        assume_mission_long_enough=True,
    )
    event = _event(mission_hours=None if hours is None else Decimal(hours))
    assert share_amount(event, share, _MONTHLY, rota=rota) == Decimal(pay)
