"""Direct tests of proportional desk duty and the further tier."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.compensation.allowance.duration.rules import (
    DutyIncrease,
    increase_monthly_duty,
)
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance


@pytest.mark.parametrize(
    ("hours", "factor"),
    [("4", "1"), ("5", "1"), ("5.5", "1.1"), ("6", "1.2"), ("6.01", "1.368")],
)
def test_desk_factor(hours: str, factor: str) -> None:
    """The first band is proportional; only a shift above six gets both."""
    rule = DutyIncrease(
        threshold=Decimal(5), cap=Decimal("0.20"), further_increase=Decimal("0.14")
    )
    assert rule.factor(Decimal(hours)) == Decimal(factor)


def test_monthly_duty_average() -> None:
    """Average positive days and leave unrelated earnings untouched."""
    rule = DutyIncrease(
        threshold=Decimal(5), cap=Decimal("0.20"), further_increase=Decimal("0.14")
    )
    rate = TimeSeries.model_validate({
        "periods": [
            {"valid_from": date(2026, 1, 1), "valid_until": None, "value": "126.62"}
        ]
    })
    ordinary = Allowance(code="A", description="Ordinary", monthly=rate)
    increased = Allowance(
        code="B", description="Desk", monthly=rate, duty_increase=rule
    )
    chain = MonthlyPayChain(
        Decimal(0),
        Decimal(0),
        ((ordinary, Decimal("126.62")), (increased, Decimal("126.62"))),
    )
    assert increase_monthly_duty(chain, None) is chain
    days = tuple((Decimal(hours), Decimal(8)) for hours in (0, 5, 6))
    assert increase_monthly_duty(chain, days).allowances == (
        (ordinary, Decimal("126.62")),
        (increased, Decimal("139.28")),
    )
