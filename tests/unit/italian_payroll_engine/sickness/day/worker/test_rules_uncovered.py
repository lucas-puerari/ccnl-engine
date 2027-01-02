"""A CCNL that pays only the days INPS leaves uncovered."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.sickness.cumulation.rules import CcnlDay
from italian_payroll_engine.sickness.day.worker.rules import worker_rate
from italian_payroll_engine.sickness.integration.models import SicknessRules

_ONE = Decimal(1)


@pytest.mark.parametrize(
    ("paid", "expected"), [(True, Decimal("0.5")), (False, Decimal("0.75"))]
)
def test_only_the_uncovered_days_are_topped_up(paid: bool, expected: Decimal) -> None:
    """INPS share 50%, target 75%: the top-up only when INPS does not pay."""
    sick = SicknessRules(carenza_integration_rate=_ONE, full_pay_integration_rate=_ONE)
    day = CcnlDay(False, Decimal("0.75"), _ONE, uncovered_only=True)
    inps = Decimal("0.5") if paid else Decimal(0)

    assert worker_rate(day, sick, inps, paid, Decimal(0)) == expected
