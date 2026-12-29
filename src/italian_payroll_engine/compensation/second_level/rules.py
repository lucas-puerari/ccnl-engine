"""Pay the second-level elements of the employer as allowances of the level."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.compensation.second_level.inputs import SecondLevelAgreement
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
    DecisionOrigin,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.compensation.second_level.inputs import (
        SecondLevelElement,
    )
    from italian_payroll_engine.period.context.services import RunContext

__all__ = [
    "CAPABILITY",
    "second_level_decisions",
    "with_second_level_elements",
]

#: Capability of each kind of agreement, as the registry names it.
CAPABILITY = {
    SecondLevelAgreement.COMPANY: "company_supplement",
    SecondLevelAgreement.TERRITORIAL: "territorial_supplement",
}
_MONTHS = 12


def with_second_level_elements(
    ccnl: CCNL,
    level_code: str,
    elements: tuple[SecondLevelElement, ...],
    day: date,
) -> CCNL:
    """Return the CCNL with the elements in force among the allowances of the levels.

    An element that applies to the level of the worker ``level_code``
    joins every level, one listing other levels joins those: the chain of
    an apprentice paid on another level (under-classification, the
    midpoint of two levels, a reference level) pays it as the chain of the
    destination would.  An element listed for the level the apprentice is
    paid on and not for the destination is paid too (maintainer decision
    of 2026-12-06, general criterion: worker-favourable reading; the CCNL
    pays the apprentice as the lower level, the caller states the
    destination as the level of the worker).

    Returns:
        ``ccnl`` unchanged when no element is in force on ``day``; else a
        copy whose levels pay each element that applies to them as a
        fixed allowance, scaled by part time, partial months and extra
        months like an allowance of the CCNL.
    """
    paid = {
        level.code: tuple(
            e
            for e in elements
            if e.applies_to(level.code, day) or e.applies_to(level_code, day)
        )
        for level in ccnl.levels
    }
    if not any(paid.values()):
        return ccnl
    levels = tuple(
        _with(level, tuple(_allowance(e) for e in paid[level.code]))
        for level in ccnl.levels
    )
    return ccnl.model_copy(update={"levels": levels})


def _with(level: Level, added: tuple[Allowance, ...]) -> Level:
    if not added:
        return level
    return level.model_copy(
        update={"fixed_allowances": (*level.fixed_allowances, *added)}
    )


def _allowance(element: SecondLevelElement) -> Allowance:
    return Allowance(
        code=element.code,
        description=f"{element.agreement.value} agreement element {element.code}",
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=date.min, valid_until=None, value=element.monthly
                ),
            )
        ),
        months_per_year=None if element.extra_months else _MONTHS,
        tfr_relevant=element.tfr_relevant,
        apprenticeship_pct_relevant=element.apprenticeship_pct,
        territorial=element.agreement is SecondLevelAgreement.TERRITORIAL,
        company=element.agreement is SecondLevelAgreement.COMPANY,
    )


def second_level_decisions(ctx: RunContext) -> tuple[CalculationDecision, ...]:
    """Return one decision per element of the employer in force on the run.

    Returns:
        ``caller_supplied_amount`` with the full-time monthly amount, under
        the capability of its kind of agreement and with a caller-supplied
        origin: no bundled source backs the amount.  Nothing for an element
        that applies on the competence date neither to the level of the
        worker nor to the level the run's chain is paid on (the chain of
        the competence date holds only the elements in force then).
    """
    day = ctx.contract.tctx.pay
    chained = {a.code for a, _ in ctx.regular_chain.allowances}
    return tuple(
        CalculationDecision(
            capability=CAPABILITY[e.agreement],
            status=CalculationStatus.FINAL,
            reason_code="caller_supplied_amount",
            rule=f"request:employer.second_level_elements.{e.code}",
            rule_version="request",
            inputs={
                "fields": "monthly",
                "monthly": str(e.monthly),
                "element": e.code,
                "valid_from": e.valid_from.isoformat(),
                "levels": ",".join(e.levels) or "all",
            },
            amount=Decimal(e.monthly),
            origin=DecisionOrigin.CALLER_SUPPLIED,
        )
        for e in ctx.request.employer.second_level_elements
        if e.applies_to(ctx.request.level_code, day) or e.code in chained
    )
