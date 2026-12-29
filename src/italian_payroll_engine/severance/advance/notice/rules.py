"""The notices of an advance on the TFR a run pays."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.severance.advance.inputs import FEATURE

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.severance.advance.models import TfrAdvanceRule
    from italian_payroll_engine.severance.settlement.gap.models import _Gap

__all__ = ["advance_notice", "beyond_clause", "unchecked"]


def advance_notice(code: str, message: str) -> CalculationIssue:
    """Return a notice of an advance the run pays all the same.

    Returns:
        A provisional issue that does not block the run.
    """
    return CalculationIssue(
        code=code,
        capability=FEATURE,
        message=message,
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        blocks=False,
    )


def beyond_clause(
    rule: TfrAdvanceRule, amount: Decimal, accrued: Decimal, taken: Decimal
) -> tuple[CalculationIssue, ...]:
    """Return the notices of an advance the worker could not demand.

    Returns:
        One notice above the share of the accrued TFR and one for a second
        advance of the year; empty within the clause.
    """
    clause = rule.provenance.location
    section = "CCNL" if clause is None else f"CCNL {clause.section}"
    issues = []
    limit = money(rule.max_share * accrued)
    if amount > limit:
        issues.append(
            advance_notice(
                "tfr_advance_above_share",
                f"the advance of {amount} is above {rule.max_share:.0%} of the TFR "
                f"accrued, {limit} of {accrued} before the revaluation of the "
                f"year ({section}): the worker cannot demand it, the employer may "
                "pay it, and the run pays it whole",
            )
        )
    if rule.once_a_year and taken:
        issues.append(
            advance_notice(
                "tfr_advance_second_of_year",
                f"advances of {taken} were already paid in the year and the "
                f"worker may ask for one a year ({section}): the employer may pay "
                "another, and the run pays it",
            )
        )
    return tuple(issues)


def unchecked(gap: _Gap) -> CalculationIssue:
    """Return the issue of an advance not checked against the TFR accrued.

    Returns:
        An incomplete issue with the fact or the cause of ``gap``.
    """
    return CalculationIssue(
        code=f"tfr_advance_{gap.reason}",
        capability=FEATURE,
        message=f"the advance is paid as stated, not checked against the TFR: "
        f"{gap.message}",
        status=CalculationStatus.INCOMPLETE,
        fact=gap.fact,
        cause=gap.cause,
    )
