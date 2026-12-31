"""The cut of the employer contributions of a building firm on one run.

INPS circ. 131/2026 par. 2 and 3: the cut is owed on the contributions other
than the pension ones, less the 0.30% for continuing training and net of the
compensations of the TFR conferred (D.Lgs. 252/2005 art. 10), for the "soli
operai occupati per 40 ore a settimana", not for part-time workers nor for a
worker with another relief that admits no other cut: each exemption of
:mod:`~italian_payroll_engine.contribution.exemption.inputs` "non è cumulabile con altri
esoneri o riduzioni delle aliquote di finanziamento" (DL 60/2024 artt. 22 c. 8,
23 c. 5, 24 c. 8; INPS circ. 82/2026 par. 7: "né con le riduzioni contributive
previste per il settore dell'edilizia").  It changes the cost of the employer,
never the pay of the worker.  The sources do not name the
apprentices, whose rates are already reduced by law: they take no cut.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.contribution.cigo.activity.rules import cigo_activity
from italian_payroll_engine.contribution.exemption.services import EXEMPTION_COMPONENT
from italian_payroll_engine.contribution.exemption.social.services import (
    SOCIAL_EMPLOYER,
)
from italian_payroll_engine.contribution.results import ContributionComponent
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.full_time.rules import part_time_ratio
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.limitation.types import ResultTotal
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.regime.models import EmployerActivity
from italian_payroll_engine.severance.relief.services import (
    GUARANTEE_FUND_COMPONENT,
    RELIEF_COMPONENT,
)

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _PeriodAmounts
    from italian_payroll_engine.contribution.building.models import BuildingReduction
    from italian_payroll_engine.contribution.results import ContributionBreakdown
    from italian_payroll_engine.period.context.services import RunContext

__all__ = [
    "BUILDING_COMPONENT",
    "BUILDING_RATE_UNKNOWN",
    "BUILDING_REDUCTION_UNKNOWN",
    "building_decisions",
    "building_reduced",
    "with_building_reduction",
]

#: Component of the cut in the INPS breakdown.
BUILDING_COMPONENT = "building_reduction"
_CAPABILITY = "inps_employer"
_COST = frozenset({ResultTotal.EMPLOYER_COST})
_ZERO = Decimal(0)

#: The firm does not say whether the INPS admitted it to the cut.
BUILDING_REDUCTION_UNKNOWN = CalculationIssue(
    code="building_reduction_unknown",
    capability=_CAPABILITY,
    message=(
        "a building firm the INPS admitted (form Rid-Edil, code 7N) pays less "
        "employer contributions on its full-time operai (D.L. 244/1995 art. 29 "
        "c. 2); the employer cost shown takes no cut; state "
        "EmployerProfile.building_reduction"
    ),
    status=CalculationStatus.PROVISIONAL,
    fact="building_reduction",
    blocks=False,
    totals=_COST,
)

#: The decree of the year is not in the bundle.
BUILDING_RATE_UNKNOWN = CalculationIssue(
    code="building_reduction_rate_unknown",
    capability=_CAPABILITY,
    message=(
        "the decree that sets the cut of the building contributions for the "
        "year (D.L. 244/1995 art. 29 c. 2) is not in the bundle: the employer "
        "cost shown takes no cut"
    ),
    status=CalculationStatus.PROVISIONAL,
    cause=IssueCause.RULE,
    blocks=False,
    totals=_COST,
)


def _building_firm(ctx: RunContext) -> bool:
    """Return whether the contributions are those of a building firm.

    Returns:
        ``True`` in the INPS sector of the building industry and for a craft
        firm whose activity is construction.
    """
    ccnl = ctx.contract.ccnl
    if ccnl.meta.tax_sector is TaxSector.EDILIZIA:
        return True
    activity = cigo_activity(ccnl, ctx.request.employer.activity)
    return (
        ccnl.meta.tax_sector is TaxSector.ARTIGIANATO
        and activity is EmployerActivity.CONSTRUCTION
    )


def with_building_reduction(
    rule: BuildingReduction, breakdown: ContributionBreakdown
) -> ContributionBreakdown:
    """Return ``breakdown`` less the cut of the year.

    Returns:
        The breakdown with a negative employer component and the employer
        total cut by it; unchanged without contributions the cut reaches.
    """
    amounts = {c.name: c for c in breakdown.components}
    ordinary = amounts.get("non_ivs_employer")
    if ordinary is None:
        return breakdown
    compensations = sum(
        (
            amounts[name].amount
            for name in (GUARANTEE_FUND_COMPONENT, RELIEF_COMPONENT)
            if name in amounts
        ),
        _ZERO,
    )
    outside = money(ordinary.base * rule.excluded_rate)
    eligible = max(_ZERO, ordinary.amount + compensations - outside)
    amount = money(eligible * rule.share)
    if not amount:
        return breakdown
    component = ContributionComponent(
        BUILDING_COMPONENT, eligible, -rule.share, -amount
    )
    return replace(
        breakdown,
        employer=breakdown.employer - amount,
        components=(*breakdown.components, component),
    )


def building_reduced(
    ctx: RunContext, amounts: _PeriodAmounts, breakdown: ContributionBreakdown
) -> tuple[_PeriodAmounts, ContributionBreakdown]:
    """Return the amounts and breakdown of the run less the building cut.

    Returns:
        The employer contributions cut for a full-time operaio of a firm
        that states its admission; unchanged with a notice when the firm
        does not say, or when the decree of the year is not known.

    Raises:
        InvalidInputError: When the firm states the cut and is not a
            building one.
    """
    stated = ctx.request.employer.building_reduction
    if not _building_firm(ctx):
        if stated:
            msg = "EmployerProfile.building_reduction: the cut is for building firms"
            raise InvalidInputError(msg, feature=_CAPABILITY)
        return amounts, breakdown
    reliefs = {EXEMPTION_COMPONENT, SOCIAL_EMPLOYER}
    if (
        stated is False
        or ctx.worker_category is not WorkerCategory.OPERAIO
        or isinstance(ctx.request.contract_type, Apprentice)
        or part_time_ratio(ctx.request) is not None
        or any(c.name in reliefs for c in breakdown.components)
    ):
        return amounts, breakdown
    inps = ctx.contract.year_rules.inps
    rule = None if inps is None else inps.building_reduction
    if stated is None or rule is None:
        issue = BUILDING_REDUCTION_UNKNOWN if stated is None else BUILDING_RATE_UNKNOWN
        return replace(amounts, issues=(*amounts.issues, issue)), breakdown
    cut = with_building_reduction(rule, breakdown)
    return replace(amounts, inps_employer=cut.employer), cut


def building_decisions(
    ctx: RunContext, breakdown: ContributionBreakdown
) -> tuple[CalculationDecision, ...]:
    """Trace the building cut of the run.

    Returns:
        One decision with the amount cut and the share; none without a cut.
    """
    found = next(
        (c for c in breakdown.components if c.name == BUILDING_COMPONENT), None
    )
    if found is None:
        return ()
    return (
        CalculationDecision(
            capability=_CAPABILITY,
            status=CalculationStatus.FINAL,
            reason_code="building_reduction_applied",
            rule="dl-244-1995-art29-c2",
            rule_version=str(ctx.fiscal_year),
            inputs={"base": str(found.base), "share": str(-found.rate)},
            amount=-found.amount,
        ),
    )
