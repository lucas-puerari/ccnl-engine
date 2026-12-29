"""Reject nonzero home-work premiums that the selected CCNL does not define."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.home_work.inputs import HomeWorkFacts
from italian_payroll_engine.compensation.home_work.policies import home_work_basis
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import WorkerCategory
from tests.mutation.italian_payroll_engine.compensation.home_work.test_policies import (
    _CCNL,
    _request,
)


@pytest.mark.parametrize(
    "field", ["night_hours", "holiday_hours", "night_holiday_hours"]
)
def test_unsupported_home_work_premium_is_rejected(field: str) -> None:
    """One positive hour is refused when the agreement has no share for it."""
    facts = HomeWorkFacts(Decimal(100), **{field: Decimal(1)})
    with pytest.raises(InvalidInputError) as raised:
        home_work_basis(
            _request(home_work=facts), _CCNL, date(2026, 3, 1), WorkerCategory.OPERAIO
        )
    assert raised.value.field == f"HomeWorkFacts.{field}"


@pytest.mark.parametrize(
    "field", ["night_hours", "holiday_hours", "night_holiday_hours"]
)
def test_zero_unsupported_home_work_premium_is_allowed(field: str) -> None:
    """Exactly zero adds no unsupported premium to the tariff pay."""
    facts = HomeWorkFacts(Decimal(100), **{field: Decimal(0)})
    assert (
        home_work_basis(
            _request(home_work=facts), _CCNL, date(2026, 3, 1), WorkerCategory.OPERAIO
        )
        is not None
    )
