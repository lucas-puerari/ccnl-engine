"""A negative total of a run is reported with what it should have been."""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.reconciliation.sign.validators import check_signs
from italian_payroll_engine.reconciliation.types import (
    InvariantCode,
    ReconciliationViolation,
)
from tests.unit.italian_payroll_engine.reconciliation.builders import ResultBuilder


def test_negative_totals_are_reported_against_zero() -> None:
    """Gross and net below zero give one violation each."""
    result = ResultBuilder(period_gross=Decimal(-1), period_net=Decimal(-2)).build()

    assert check_signs(result) == [
        ReconciliationViolation(
            InvariantCode.GROSS_NON_NEGATIVE,
            "period_gross is negative",
            Decimal(0),
            Decimal(-1),
        ),
        ReconciliationViolation(
            InvariantCode.NET_PAY_NON_NEGATIVE,
            "period_net is negative",
            Decimal(0),
            Decimal(-2),
        ),
    ]
