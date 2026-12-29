"""The issue of an element a second-level premium replaces, when not stated.

An element of guarantee is paid only by an employer without a premium of
company or territorial bargaining (``Allowance.replaced_by``
``second_level_premium``).  When ``EmployerProfile.second_level_premium``
is not stated the run leaves the element out and names the missing fact,
unless the CCNL data pays it by default (``Allowance.paid_when_unstated``,
Chimica elemento perequativo): then it is paid and the run gives a notice
that does not block it.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["PREMIUM_FACT", "premium_issue"]

PREMIUM_FACT = "second_level_premium"


def _paid_unstated(ctx: RunContext) -> tuple[str, ...]:
    """Return the elements of the level paid while the premium is not stated.

    Returns:
        The sorted codes of the level's ``paid_when_unstated`` elements in
        force on the competence date, when the employer does not state the
        premium; else empty.
    """
    if ctx.request.employer.second_level_premium is not None:
        return ()
    contract = ctx.contract
    day = contract.tctx.competence
    level = contract.ccnl.level_by_code(contract.level.code)
    return tuple(
        sorted(
            a.code
            for a in level.fixed_allowances
            if a.replaced_by == PREMIUM_FACT
            and a.paid_when_unstated
            and a.monthly.applies_on(day)
        )
    )


def premium_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the missing-fact issue of an element of guarantee.

    Returns:
        An incomplete issue naming ``second_level_premium`` when the level
        has an element a company premium replaces, left out because the
        employer does not say whether it pays one; a notice that does not
        block when the element is paid by default; else ``None``.
    """
    unknown = ctx.contract.premium_unknown
    if unknown:
        return CalculationIssue(
            code="second_level_premium_unknown",
            capability="base_salary",
            message=(
                f"the level pays {', '.join(unknown)} only to the workers of a "
                "firm that pays no premium of company or territorial "
                "bargaining, and the employer does not say whether it pays "
                "one: the amounts shown leave it out; state "
                "EmployerProfile.second_level_premium"
            ),
            status=CalculationStatus.INCOMPLETE,
            fact=PREMIUM_FACT,
        )
    paid = _paid_unstated(ctx)
    if not paid:
        return None
    return CalculationIssue(
        code="second_level_premium_unknown",
        capability="base_salary",
        message=(
            f"the level pays {', '.join(paid)} only to the workers of a firm "
            "that pays no premium of company or territorial bargaining, and "
            "the employer does not say whether it pays one: the amounts shown "
            "pay it; state EmployerProfile.second_level_premium true when the "
            "firm has such a premium"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact=PREMIUM_FACT,
        blocks=False,
    )
