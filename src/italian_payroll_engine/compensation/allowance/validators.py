"""Disclose a declared payment reading on an allowance actually paid."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain


def allowance_payment_notices(
    chain: MonthlyPayChain, roles: frozenset[str] | None
) -> tuple[CalculationIssue, ...]:
    """Explain role-specific readings without suppressing payment.

    Returns:
        Nonblocking notices for the paid allowances and stated roles.
    """
    return tuple(
        CalculationIssue(
            code="allowance_payment_reading",
            capability="fixed_allowance",
            message=notice,
            status=CalculationStatus.PROVISIONAL,
            cause=IssueCause.RULE,
            blocks=False,
            source=None
            if allowance.provenance is None
            else allowance.provenance.location,
        )
        for allowance, value in chain.allowances
        if value > 0
        for role, notice in allowance.payment_notices_by_role.items()
        if role in (roles or ())
    )
