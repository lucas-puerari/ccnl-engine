"""The zero contributions of a disadvantaged worker of a type-B social coop.

L. 381/1991 art. 4 c. 3: "Le aliquote complessive della contribuzione per
l'assicurazione obbligatoria previdenziale ed assistenziale dovute dalle
cooperative sociali, relativamente alla retribuzione corrisposta alle
persone svantaggiate di cui al presente articolo [...] sono ridotte a zero";
INPS circ. 296/1992 par. 2.1: "L'esonero contributivo, che comprende anche
la quota a carico del lavoratore".  The caller states that the employer is a
type-B social cooperative and the worker a disadvantaged person of c. 1
documented by the public administration (c. 2).  The detainees and
internees of c. 3-bis take 95% instead: D.M. 24 luglio 2014 n. 148 art. 8
c. 1, "sono ridotte nella misura del 95 per cento per gli anni a decorrere
dal 2013 e fino all'adozione di un nuovo decreto ministeriale [...] per
quanto attiene alle quote a carico dei datori di lavoro e dei lavoratori",
and INPS circ. 27/2019 par. 6: "l'agevolazione non trova applicazione sul
contributo dello 0,30 per cento previsto dall'articolo 25, comma 4, della
legge 21 dicembre 1978, n. 845".  The caller states the detainee also for
the 18 or 24 months after the release (art. 8 c. 2).  Cutting the employee
share raises the taxable income of the run.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.contribution.exemption.inputs import EXEMPTION_FEATURE
from italian_payroll_engine.contribution.results import ContributionComponent
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from italian_payroll_engine.contribution.results import ContributionBreakdown
    from italian_payroll_engine.period.context.services import RunContext

__all__ = [
    "DETAINEE_RELIEF",
    "SOCIAL_EMPLOYEE",
    "SOCIAL_EMPLOYER",
    "ZERO_RELIEF",
    "SocialRelief",
    "social_decisions",
    "social_relief",
    "with_social_relief",
]

#: Components of the relief in the INPS breakdown.
SOCIAL_EMPLOYEE = "social_coop_employee_relief"
SOCIAL_EMPLOYER = "social_coop_employer_relief"
_FIELD = "Employment.type_b_disadvantaged"
_DETAINEE_FIELD = "Employment.type_b_detainee"


@dataclass(frozen=True)
class SocialRelief:
    """The cut of the contributions of a worker of a type-B social cooperative.

    Attributes:
        share: Share of both totals cut: 1 for the disadvantaged worker of
            c. 3, 0.95 for the detainee of c. 3-bis.
        excluded_rate: Employer rate on the full base the cut leaves out:
            the 0.30% of L. 845/1978 art. 25 c. 4 for the detainee.
        rule: The rule the decision cites.
    """

    share: Decimal
    excluded_rate: Decimal
    rule: str


#: L. 381/1991 art. 4 c. 3: both shares reduced to zero.
ZERO_RELIEF = SocialRelief(Decimal(1), Decimal(0), "l-381-1991-art4-c3")
#: D.M. 148/2014 art. 8 c. 1 and INPS circ. 27/2019: 95%, the 0.30% left out.
DETAINEE_RELIEF = SocialRelief(Decimal("0.95"), Decimal("0.0030"), "dm-148-2014-art8")


def social_relief(ctx: RunContext) -> SocialRelief | None:
    """Return the relief of L. 381/1991 art. 4 of the run.

    Returns:
        The zero contributions of c. 3 for a worker stated disadvantaged,
        the 95% of c. 3-bis for a worker stated detainee; ``None``
        otherwise.

    Raises:
        InvalidInputError: For both facts at once, for domestic or public
            employment, or with another exemption stated: no source lets
            them add up.
    """
    disadvantaged = bool(ctx.request.type_b_disadvantaged)
    detainee = bool(ctx.request.type_b_detainee)
    if not (disadvantaged or detainee):
        return None
    field = _DETAINEE_FIELD if detainee else _FIELD
    if disadvantaged and detainee:
        msg = f"{_FIELD} and {_DETAINEE_FIELD}: c. 3 excludes the persons of c. 3-bis"
        raise InvalidInputError(msg, feature=EXEMPTION_FEATURE)
    inps = ctx.contract.year_rules.inps
    if inps is None or inps.public_funds:
        msg = f"{field}: the relief is for social cooperatives"
        raise InvalidInputError(msg, feature=EXEMPTION_FEATURE)
    if ctx.request.contribution_exemption or ctx.request.mothers_exemption:
        msg = f"{field}: no source adds it to another exemption"
        raise InvalidInputError(msg, feature=EXEMPTION_FEATURE)
    return DETAINEE_RELIEF if detainee else ZERO_RELIEF


def with_social_relief(
    relief: SocialRelief | None, breakdown: ContributionBreakdown
) -> ContributionBreakdown:
    """Return ``breakdown`` with both shares of the contributions cut.

    The employer share is cut on its total less the excluded rate of the
    full base (the base of ``non_ivs_employer``).

    Returns:
        The breakdown with two negative components and the employee and
        employer totals cut by the share; unchanged without the relief.
    """
    if relief is None:
        return breakdown
    full_base = next(
        (c.base for c in breakdown.components if c.name == "non_ivs_employer"),
        Decimal(0),
    )
    eligible = max(
        Decimal(0), breakdown.employer - money(full_base * relief.excluded_rate)
    )
    employee_cut = money(breakdown.employee * relief.share)
    employer_cut = money(eligible * relief.share)
    employee = ContributionComponent(
        SOCIAL_EMPLOYEE, breakdown.employee, -relief.share, -employee_cut
    )
    employer = ContributionComponent(
        SOCIAL_EMPLOYER, eligible, -relief.share, -employer_cut
    )
    return replace(
        breakdown,
        employee=breakdown.employee - employee_cut,
        employer=breakdown.employer - employer_cut,
        components=(*breakdown.components, employee, employer),
    )


def social_decisions(
    ctx: RunContext, breakdown: ContributionBreakdown
) -> tuple[CalculationDecision, ...]:
    """Trace the relief of the run.

    Returns:
        One decision with the contributions cut; none without the relief.
    """
    relief = social_relief(ctx)
    if relief is None:
        return ()
    cut = {c.name: -c.amount for c in breakdown.components}
    return (
        CalculationDecision(
            capability=EXEMPTION_FEATURE,
            status=CalculationStatus.FINAL,
            reason_code="social_coop_relief_applied",
            rule=relief.rule,
            rule_version=str(ctx.fiscal_year),
            inputs={
                "employee": str(cut.get(SOCIAL_EMPLOYEE, Decimal(0))),
                "employer": str(cut.get(SOCIAL_EMPLOYER, Decimal(0))),
            },
            amount=cut.get(SOCIAL_EMPLOYEE, Decimal(0))
            + cut.get(SOCIAL_EMPLOYER, Decimal(0)),
        ),
    )
