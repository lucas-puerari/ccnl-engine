"""Share a grade increase across the individual elements it can absorb."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.agreement.validity.rules import SeriesGapError
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.individual.inputs import IndividualElement
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.seniority.inputs import SeniorityFact

_ZERO = Decimal(0)


class PromotionAbsorption(BaseModel):
    """The codes an increase to a higher grade absorbs, collectively."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    codes: frozenset[str] = Field(min_length=1)
    provenance: RuleProvenance


def _promotion(
    ccnl: CCNL, level: Level, seniority: SeniorityFact | None, day: date
) -> tuple[date, Decimal] | None:
    """Value the current mandatory passage or the recorded latest move.

    Returns:
        The effective day and tabellare increase, at that day's rates.
    """
    stated = None if seniority is None else seniority.promotion
    if (
        level.transition_to is not None
        and level.transition_by is not None
        and level.transition_by <= day
    ):
        old, new, effective = (
            level,
            ccnl.level_by_code(level.transition_to),
            level.transition_by,
        )
    elif stated is not None and stated.effective_on <= day:
        old, new, effective = (
            ccnl.level_by_code(stated.from_level),
            level,
            stated.effective_on,
        )
    else:
        return None
    try:
        increase = new.base_salary.value_at(effective) - old.base_salary.value_at(
            effective
        )
    except SeriesGapError:
        return None
    return effective, max(_ZERO, increase)


def absorb_promotion(
    ccnl: CCNL,
    level: Level,
    elements: tuple[IndividualElement, ...],
    amounts: dict[str, Decimal],
    day: date,
    seniority: SeniorityFact | None,
) -> dict[str, Decimal]:
    """Apply one shared cap to amounts the worker was already receiving.

    The promotion increase is the difference of two grades at the same date.
    Ordinary absorption compares dates in a single grade or values new steps;
    it never spends this cross-grade difference, even on a table change date.

    Keep the more valuable deferred-pay elements where the agreement does
    not set the order of absorption. Treat an undated amount as already current.

    Returns:
        The paid amounts after the single promotion increase is allocated.
    """
    policy = ccnl.parameters.promotion_absorption
    if policy is None:
        return amounts
    change = _promotion(ccnl, level, seniority, day)
    if change is None:
        return amounts
    effective, budget = change
    candidates = (
        element
        for element in elements
        if element.code in policy.codes
        and element.as_of is not None
        and element.as_of < effective
    )
    paid = dict(amounts)
    for element in sorted(
        candidates, key=lambda e: (e.extra_months, e.tfr_relevant, e.code)
    ):
        cut = min(budget, paid[element.code])
        paid[element.code] -= cut
        budget -= cut
    return paid
