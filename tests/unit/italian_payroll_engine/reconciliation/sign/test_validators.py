"""Sign violations report the offending amount and the applicable floor."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine.contribution.additional_ivs.rules import (
    SETTLEMENT_COMPONENT,
)
from italian_payroll_engine.contribution.results import (
    ContributionBreakdown,
    ContributionComponent,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.reconciliation.sign.validators import (
    check_account_non_negative,
    check_signs,
)
from italian_payroll_engine.reconciliation.types import (
    InvariantCode,
    ReconciliationViolation,
)
from tests.unit.italian_payroll_engine.reconciliation.builders import (
    ResultBuilder,
    ledger_entry,
)


@pytest.mark.parametrize(
    ("account", "code", "floor"),
    [
        (
            AccountKind.EMPLOYEE_CONTRIBUTIONS,
            InvariantCode.EMPLOYEE_CONTRIBUTION_NON_NEGATIVE,
            Decimal("-2.00"),
        ),
        (
            AccountKind.EMPLOYER_CONTRIBUTIONS,
            InvariantCode.EMPLOYER_CONTRIBUTION_NON_NEGATIVE,
            Decimal("0.00"),
        ),
    ],
)
def test_only_employee_contributions_can_post_the_ivs_settlement_credit(
    account: AccountKind, code: InvariantCode, floor: Decimal
) -> None:
    """The €2 IVS credit lowers only the employee floor; equality is allowed."""
    below_floor = floor - Decimal("0.01")
    result = ResultBuilder(
        ledger_entries=(
            ledger_entry("at_floor", account, floor),
            ledger_entry("below_floor", account, below_floor),
        )
    ).build()
    result = replace(
        result,
        contribution_breakdown=ContributionBreakdown(
            employee=Decimal("-2.00"),
            employer=Decimal(0),
            components=(
                ContributionComponent(
                    SETTLEMENT_COMPONENT,
                    Decimal(-200),
                    Decimal("0.01"),
                    Decimal("-2.00"),
                ),
            ),
        ),
    )

    (violation,) = check_account_non_negative(result, account, code)

    assert violation.invariant_id is code
    assert violation.expected == floor
    assert violation.actual == below_floor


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
