"""Direct checks of mutually exclusive daily allowance clauses."""

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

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
