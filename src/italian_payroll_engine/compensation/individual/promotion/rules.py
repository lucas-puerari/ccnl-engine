"""Share a grade increase across the individual elements it can absorb."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.individual.inputs import IndividualElement
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.seniority.inputs import SeniorityFact

_ZERO = Decimal(0)


def _promotion(
    ccnl: CCNL, level: Level, seniority: SeniorityFact | None, day: date
) -> tuple[date, Decimal] | None:
    """Value the current mandatory passage or the recorded latest move.

    Returns:
        The effective day and increase at the eve's rates, or at the
        effective day's rates if the eve has no price for both grades.
    """
    stated = None if seniority is None else seniority.promotion
    automatic = _automatic(level, day)
    if automatic is not None:
        destination, effective = automatic
        old, new = level, ccnl.level_by_code(destination)
    elif stated is not None and stated.effective_on <= day:
        old, new, effective = (
            ccnl.level_by_code(stated.from_level),
            level,
            stated.effective_on,
        )
    else:
        return None
    eve = effective - timedelta(days=1) if effective > date.min else effective
    before, after = _minimum(old, eve), _minimum(new, eve)
    if before is None or after is None:
        before, after = _minimum(old, effective), _minimum(new, effective)
    if before is None or after is None:
        return None
    return effective, max(_ZERO, after - before)


def _automatic(level: Level, day: date) -> tuple[str, date] | None:
    """Find a mandatory passage effective by this day.

    Returns:
        The destination code and date, or None before an applicable passage.
    """
    code, effective = level.transition_to, level.transition_by
    if code is None or effective is None or effective > day:
        return None
    return code, effective


def _minimum(level: Level, day: date) -> Decimal | None:
    """Look up the grade's minimum without requiring a priced period.

    Returns:
        The minimum in force, or None before the table or in a gap.
    """
    period = level.base_salary.period_at(day)
    return None if period is None else period.value


def absorb_promotion(
    ccnl: CCNL,
    level: Level,
    elements: tuple[IndividualElement, ...],
    amounts: dict[str, Decimal],
    day: date,
    seniority: SeniorityFact | None,
) -> dict[str, Decimal]:
    """Apply one shared cap to amounts the worker was already receiving.

    A same-day table rise belongs to ordinary absorption, not the promotion.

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
