"""Direct checks of mutually exclusive daily allowance clauses."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.presence.models import DailyPresenceAllowance


def _base() -> DailyPresenceAllowance:
    """Use a real series for an otherwise independent allowance.

    Returns:
        A valid allowance with a catalog rate.
    """
    work = load_ccnl("trasporto-aereo-assaeroporti").parameters
    assert work is not None
    assert work.daily_presence_allowances
    return work.daily_presence_allowances[0]


@pytest.mark.parametrize(
    ("updates", "message"),
    [
        ({"daily_divisor": 0}, "daily duty divisor and floor must be positive"),
        ({"duty_floor": Decimal(0)}, "daily duty divisor and floor must be positive"),
        (
            {"duty_floor": Decimal("1.01")},
            "daily duty divisor and floor must be positive",
        ),
        (
            {"duty_floor": Decimal("0.5"), "ferie_from": date(2026, 1, 1)},
            "daily duty has no ferie or tabellare divisor",
        ),
        (
            {"duty_floor": Decimal("0.5"), "tabellare_divisors": {5: 22}},
            "daily duty has no ferie or tabellare divisor",
        ),
        ({"day_kind": "ferie"}, "paid on the ferie from no date"),
    ],
)
def test_duty_constraints(updates: dict[str, object], message: str) -> None:
    """Reject each invalid combination independently."""
    data = _base().model_dump()
    data.update(
        ferie_from=None, tabellare_divisors={}, duty_floor=None, daily_divisor=1
    )
    data.update(updates)
    with pytest.raises(ValidationError, match=message):
        DailyPresenceAllowance.model_validate(data)


def test_floor_at_one_is_valid() -> None:
    """The inclusive upper boundary is accepted."""
    data = _base().model_dump()
    data.update(ferie_from=None, tabellare_divisors={}, duty_floor=Decimal(1))
    assert DailyPresenceAllowance.model_validate(data).duty_floor == Decimal(1)


def test_a_daily_rate_uses_the_duty_divisor() -> None:
    """The EUR 9 rate divided over three duties is EUR 3, not EUR 27."""
    day = date(2026, 1, 1)
    rate = TimeSeries(
        periods=(ValidityPeriod(valid_from=day, valid_until=None, value=Decimal(9)),)
    )
    allowance = DailyPresenceAllowance(
        code="duty", description="Duty", rate=rate, daily_divisor=3
    )
    assert allowance.daily_amount(day, Decimal(1000), None) == Decimal(3)


@pytest.mark.parametrize(
    ("role", "excluded", "roles", "eligible"),
    [
        (None, ("cashier", "driver"), frozenset({"driver"}), False),
        (None, ("cashier", "driver"), frozenset({"clerk"}), True),
        (None, "cashier", frozenset({"cashier"}), False),
        (None, "cashier", frozenset({"clerk"}), True),
        ("guard", None, frozenset({"clerk"}), False),
        ("guard", None, frozenset({"guard"}), True),
        ("guard", ("driver",), frozenset({"guard", "driver"}), False),
    ],
)
def test_a_role_qualifies_unless_one_of_the_excluded_ones_is_held(
    role: str | None,
    excluded: str | tuple[str, ...] | None,
    roles: frozenset[str],
    *,
    eligible: bool,
) -> None:
    """A cash or driving duty takes the worker out of the daily rate."""
    rule = _base().model_copy(update={"role": role, "excluded_role": excluded})
    assert rule.applies(roles) is eligible
