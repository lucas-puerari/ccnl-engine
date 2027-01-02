"""Structured refusals when a competence run cannot close."""

from __future__ import annotations

import pytest

from italian_payroll_engine.balance.competence.order.validators import check_next
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.run.models import PayrollRunId


@pytest.mark.parametrize(
    ("closed", "candidate", "reason"),
    [
        ("2026-06-fourteenth", "2026-07-fourteenth", "already closed"),
        ("2026-08-termination", "2026-08-regular", "ended the employment"),
        ("2026-09-regular", "2026-08-regular", "out of order"),
    ],
    ids=["same_entitlement", "employment_ended", "later_regular_month"],
)
def test_competence_order_refusals_identify_the_field_and_feature(
    closed: str, candidate: str, reason: str
) -> None:
    """Every order refusal points callers to their competence run history."""
    with pytest.raises(InvalidInputError, match=reason) as error:
        check_next((PayrollRunId.parse(closed),), PayrollRunId.parse(candidate))

    assert error.value.field == "EmploymentAccrualState.competence_runs"
    assert error.value.feature == "accrual_state"
