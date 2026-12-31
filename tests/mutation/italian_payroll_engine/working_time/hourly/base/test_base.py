"""The hourly base without some of its elements."""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.working_time.hourly.base.results import HourlyBase
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod

_BASE = HourlyBase(
    rate=Decimal(13),
    monthly=Decimal(1300),
    divisor=Decimal(100),
    method=HourlyBaseMethod.GROSS_INCL_ALLOWANCES,
    components=(
        ("base_salary", Decimal(1000)),
        ("board", Decimal(200)),
        ("seniority", Decimal(100)),
    ),
)


def test_an_element_leaves_the_rate_and_the_monthly_pay() -> None:
    """1300 less 200 of board: 1100 over 100 hours is 11.00."""
    left = _BASE.without({"board", "bonus"})

    assert (left.monthly, left.rate, left.divisor) == (
        Decimal(1100),
        Decimal(11),
        Decimal(100),
    )
    assert left.components == (
        ("base_salary", Decimal(1000)),
        ("seniority", Decimal(100)),
    )
    assert left.method is HourlyBaseMethod.GROSS_INCL_ALLOWANCES


def test_a_base_without_the_elements_stays() -> None:
    """A code it has not changes nothing."""
    assert _BASE.without({"bonus"}) is _BASE
