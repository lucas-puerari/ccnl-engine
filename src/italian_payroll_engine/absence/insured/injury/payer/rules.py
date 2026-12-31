"""Temporary injury indemnity under the employer's INAIL position."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.contribution.inail.types import InailCoverage
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.injury_models import InjuryRules
    from italian_payroll_engine.employer.inputs import EmployerProfile

__all__ = ["injury_payer"]


def injury_payer(
    rules: InjuryRules | None, employer: EmployerProfile | None
) -> tuple[InjuryRules | None, tuple[CalculationIssue, ...]]:
    """Return the effective injury rule and any missing INAIL position notice.

    Leave agreements with a fixed insurer rule unchanged. A stated premium
    rate identifies ordinary insurance. No premium alone does not identify
    State management.

    Returns:
        The effective rule, and a nonblocking notice for an ambiguous position.
    """
    if rules is None or not rules.inail_by_employer:
        return rules, ()
    rate = None if employer is None else employer.inail_rate
    if rate is InailCoverage.STATE_MANAGED:
        return rules.model_copy(update={"inail_indemnity": False}), ()
    if isinstance(rate, Decimal):
        return rules, ()
    return rules, (
        CalculationIssue(
            code="injury_inail_position_unknown",
            capability="workplace_injury",
            fact="inail_rate",
            message=(
                "Ordinary INAIL indemnity assumed. State EmployerProfile.inail_rate "
                "as the ordinary premium rate or InailCoverage.STATE_MANAGED "
                "for State management without temporary injury indemnity."
            ),
            status=CalculationStatus.PROVISIONAL,
            blocks=False,
        ),
    )
