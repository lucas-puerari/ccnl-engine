"""Direct checks of installment plan validation and rounding."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.tax_credit.recovery.models import RecoveryPlan


@pytest.mark.parametrize(
    ("field", "invalid"),
    [
        ("kind", " \t"),
        ("original_amount", Decimal(0)),
        ("original_amount", Decimal(-1)),
        ("installment_amount", Decimal(0)),
        ("installment_amount", Decimal(-5)),
        ("installments_total", 0),
        ("installments_posted", -1),
        ("installments_posted", 8),
    ],
)
def test_invalid_plan_identifies_the_rejected_field(
    field: str, invalid: object
) -> None:
    """An invalid plan reports the recovery feature and which input to correct."""
    fields: dict[str, Any] = {
        "kind": "trattamento_integrativo",
        "original_amount": Decimal(80),
        "installment_amount": Decimal(10),
        "installments_total": 8,
        "installments_posted": 0,
    }
    fields[field] = invalid
    with pytest.raises(InvalidInputError) as error:
        RecoveryPlan(**fields)
    assert (error.value.feature, error.value.field) == (
        "recovery",
        f"RecoveryPlan.{field}",
    )


@pytest.mark.parametrize(
    ("posted", "amount"), [(0, "11.25"), (3, "11.25"), (7, "11.27")]
)
def test_last_installment_absorbs_residual(posted: int, amount: str) -> None:
    """Seven installments of €11.25 leave €11.27 out of €90.02."""
    plan = RecoveryPlan(
        "trattamento_integrativo", Decimal("90.02"), Decimal("11.25"), 8, posted
    )
    assert plan.next_installment == Decimal(amount)


def test_advance_increments_posted() -> None:
    """Advancing the €80 plan posts one €10 installment."""
    plan = RecoveryPlan(
        "trattamento_integrativo", Decimal(80), Decimal(10), 8, 0
    ).advance()
    assert (plan.installments_posted, plan.residual) == (1, Decimal(70))


def test_create_sets_installment_amount() -> None:
    """€90.04 divided by eight is €11.255, rounded up to €11.26."""
    plan = RecoveryPlan.create("trattamento_integrativo", Decimal("90.04"), 8)
    assert (
        plan.installment_amount,
        plan.installments_posted,
        plan.installments_total,
    ) == (Decimal("11.26"), 0, 8)
