"""Separately taxed arrears retain the facts of their rate decision."""

from decimal import Decimal

import pytest

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.variable_pay.arrears.models import ApartArrears


@pytest.mark.parametrize("unused", [None, Decimal(25)])
def test_at_rate_records_rate_source_and_declared_deductions(
    unused: Decimal | None,
) -> None:
    """Only a declared deduction appears in the decision inputs."""
    decision = CalculationDecision(
        capability="arrears",
        status=CalculationStatus.PROVISIONAL,
        reason_code="rate_pending",
        rule="arrears",
        rule_version="2026",
        inputs={"original": "fact"},
    )
    arrears = ApartArrears("item", Decimal(100), None, None, "policy", decision)
    expected = {
        "original": "fact",
        "separate_tax_rate": Decimal("0.2"),
        "rate_source": "caller",
    }
    if unused is not None:
        expected["unused_deductions"] = unused

    result = arrears.at_rate(Decimal("0.2"), "caller", unused, final=False)

    assert result.decision.inputs == expected
    assert result.unused_deductions == unused
    assert result.decision.status == CalculationStatus.PROVISIONAL
