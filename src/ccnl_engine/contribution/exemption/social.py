"""The zero contributions of a disadvantaged worker of a type-B social coop.

L. 381/1991 art. 4 c. 3: "Le aliquote complessive della contribuzione per
l'assicurazione obbligatoria previdenziale ed assistenziale dovute dalle
cooperative sociali, relativamente alla retribuzione corrisposta alle
persone svantaggiate di cui al presente articolo [...] sono ridotte a zero";
INPS circ. 296/1992 par. 2.1: "L'esonero contributivo, che comprende anche
la quota a carico del lavoratore".  The caller states that the employer is a
type-B social cooperative and the worker a disadvantaged person of c. 1
documented by the public administration (c. 2).  The detainees of c. 3-bis
(95% by decree) are not modelled.  Cutting the employee share raises the
taxable income of the run.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.contribution.exemption.inputs import EXEMPTION_FEATURE
from ccnl_engine.contribution.results import ContributionComponent
from ccnl_engine.decision.models import CalculationDecision, CalculationStatus
from ccnl_engine.errors import InvalidInputError

if TYPE_CHECKING:
    from ccnl_engine.contribution.results import ContributionBreakdown
    from ccnl_engine.period.context.services import RunContext

__all__ = [
    "SOCIAL_EMPLOYEE",
    "SOCIAL_EMPLOYER",
    "social_decisions",
    "social_relief",
    "with_social_relief",
]

#: Components of the relief in the INPS breakdown.
SOCIAL_EMPLOYEE = "social_coop_employee_relief"
SOCIAL_EMPLOYER = "social_coop_employer_relief"
_FIELD = "Employment.type_b_disadvantaged"


def social_relief(ctx: RunContext) -> bool:
    """Whether the run zeroes the contributions of L. 381/1991 art. 4 c. 3.

    Returns:
        ``True`` for a worker stated disadvantaged in a type-B social
        cooperative; ``False`` otherwise.

    Raises:
        InvalidInputError: For domestic or public employment, or with
            another exemption stated: no source lets them add up.
    """
    if not ctx.request.type_b_disadvantaged:
        return False
    inps = ctx.contract.year_rules.inps
    if inps is None or inps.public_funds:
        msg = f"{_FIELD}: the relief is for social cooperatives"
        raise InvalidInputError(msg, feature=EXEMPTION_FEATURE)
    if ctx.request.contribution_exemption or ctx.request.mothers_exemption:
        msg = f"{_FIELD}: no source adds it to another exemption"
        raise InvalidInputError(msg, feature=EXEMPTION_FEATURE)
    return True


def with_social_relief(
    relief: bool, breakdown: ContributionBreakdown
) -> ContributionBreakdown:
    """Return ``breakdown`` with both shares of the contributions reduced to zero.

    Returns:
        The breakdown with two negative components and zero employee and
        employer totals; unchanged without the relief.
    """
    if not relief:
        return breakdown
    employee = ContributionComponent(
        SOCIAL_EMPLOYEE, Decimal(0), Decimal(-1), -breakdown.employee
    )
    employer = ContributionComponent(
        SOCIAL_EMPLOYER, Decimal(0), Decimal(-1), -breakdown.employer
    )
    return replace(
        breakdown,
        employee=Decimal(0),
        employer=Decimal(0),
        components=(*breakdown.components, employee, employer),
    )


def social_decisions(
    ctx: RunContext, breakdown: ContributionBreakdown
) -> tuple[CalculationDecision, ...]:
    """Trace the relief of the run.

    Returns:
        One decision with the contributions reduced to zero; none without
        the relief.
    """
    if not social_relief(ctx):
        return ()
    cut = {c.name: -c.amount for c in breakdown.components}
    return (
        CalculationDecision(
            capability=EXEMPTION_FEATURE,
            status=CalculationStatus.FINAL,
            reason_code="social_coop_relief_applied",
            rule="l-381-1991-art4-c3",
            rule_version=str(ctx.fiscal_year),
            inputs={
                "employee": str(cut.get(SOCIAL_EMPLOYEE, Decimal(0))),
                "employer": str(cut.get(SOCIAL_EMPLOYER, Decimal(0))),
            },
            amount=cut.get(SOCIAL_EMPLOYEE, Decimal(0))
            + cut.get(SOCIAL_EMPLOYER, Decimal(0)),
        ),
    )
