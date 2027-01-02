"""Share a grade increase across the individual elements it can absorb."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

if TYPE_CHECKING:
    from collections.abc import Callable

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
    before, after = (_minimum(grade, effective) for grade in (old, new))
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
    *,
    ordinary_pricing: Callable[[CCNL, Level], dict[str, Decimal]] | None = None,
) -> dict[str, Decimal]:
    """Apply one shared cap to amounts the worker was already receiving.

    Ordinary pricing before an automatic passage uses the former grade. On a
    recorded move it uses the destination grade: a simultaneous increase in
    that table can include part of the grade difference. Leave that part out
    of the promotion budget to the extent ordinary absorption already used it.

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
    if ordinary_pricing is not None:
        budget -= _already_absorbed(
            ccnl, level, amounts, day, seniority, change, ordinary_pricing
        )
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


def _already_absorbed(
    ccnl: CCNL,
    level: Level,
    amounts: dict[str, Decimal],
    day: date,
    seniority: SeniorityFact | None,
    change: tuple[date, Decimal],
    ordinary_pricing: Callable[[CCNL, Level], dict[str, Decimal]],
) -> Decimal:
    """Measure the ordinary reduction attributable to the overlapping rise.

    Returns:
        The spent portion of the promotion budget, without altering ordinary pay.
    """
    stated = None if seniority is None else seniority.promotion
    if stated is None or _automatic(level, day) is not None:
        return _ZERO
    effective, budget = change
    old = ccnl.level_by_code(stated.from_level)
    overlap = min(budget, _overlap(old, level, effective))
    if not overlap:
        return _ZERO
    # Lift the destination's history by the overlapping amount. This cancels
    # just that increment on the effective day, preserving steps, later rates
    # and changes before the move. Use this price only to measure the overlap.
    series = level.base_salary
    periods = tuple(
        p.model_copy(update={"value": p.value + overlap})
        if p.valid_from < effective and p.value is not None
        else p
        for p in series.periods
    )
    without = level.model_copy(
        update={"base_salary": series.model_copy(update={"periods": periods})}
    )
    ccnl = ccnl.model_copy(
        update={
            "levels": tuple(
                without if lv.code == level.code else lv for lv in ccnl.levels
            )
        }
    )
    spent = sum(ordinary_pricing(ccnl, without).values(), _ZERO) - sum(
        amounts.values(), _ZERO
    )
    return min(overlap, max(_ZERO, spent))


def _overlap(old: Level, new: Level, effective: date) -> Decimal:
    """Separate the same-grade renewal from the cross-grade rise on a recorded move.

    Returns:
        The part of the destination's table increase not paid by an increase
        of the former grade, or zero when neither table can establish overlap.
    """
    if effective == date.min:
        return _ZERO
    eve = effective - timedelta(days=1)
    old_before, old_on = _minimum(old, eve), _minimum(old, effective)
    new_before, new_on = _minimum(new, eve), _minimum(new, effective)
    if old_before is None or old_on is None or new_before is None or new_on is None:
        return _ZERO
    return max(_ZERO, new_on - new_before - max(_ZERO, old_on - old_before))
