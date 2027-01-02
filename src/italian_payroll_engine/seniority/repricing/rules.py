"""Increments that keep an amount: stated as earned, or matured before a promotion.

The CCNL table prices the increments of a run at its level.  Two cases keep
another amount: the increments a worker states as earned at a fixed amount
(:func:`earned_seniority`), and, under a CCNL that reprices them only when
the next increment matures, those matured before a promotion
(:func:`promoted_seniority`).
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.seniority.rules import (
    _resolve_seniority_count,
    _seniority_amount,
    seniority_maximum,
)

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.seniority.inputs import EarnedIncrements, SeniorityFact
    from italian_payroll_engine.seniority.models import SeniorityIncrements
    from italian_payroll_engine.seniority.promotion.inputs import SeniorityPromotion

__all__ = ["earned_seniority", "maxed_bonus", "promoted_seniority"]

_ZERO = Decimal(0)


def _priced_months(increments: SeniorityIncrements, months: int) -> int | None:
    """Return the months that date each increment, for a CCNL that needs them.

    Returns:
        ``months`` when an increment keeps the amount in force when it
        matured (Multiservizi art. 22), for good or for some years (Legno
        art. 40), ``None`` when every one is priced on the table of the run.
    """
    dated = increments.priced_at_maturation or increments.held_steps is not None
    return months if dated else None


def _promotion_months(
    increments: SeniorityIncrements, months: int, promoted: bool
) -> int | None:
    """Use today's level amount on a promotion only when the clause requires it.

    Returns:
        None for current-rate repricing, otherwise months when dated.
    """
    rule = increments.on_promotion
    if promoted and rule is not None and rule.at_current_rate:
        return None
    return _priced_months(increments, months)


def earned_seniority(
    increments: SeniorityIncrements,
    level_code: str,
    earned: EarnedIncrements,
    months_then: int,
    months_now: int,
    as_of: date,
    *,
    worker_category: WorkerCategory | None,
    roles: frozenset[str] = frozenset(),
    months_at_change: int | None = None,
) -> Decimal:
    """Return the seniority of a worker who stated the increments matured.

    Args:
        increments: Seniority rules of the CCNL.
        level_code: Level of the run.
        earned: The increments matured and their amount on the fact date.
        months_then: Months of service on the fact date.
        months_now: Months of service on the run.
        as_of: Date the CCNL amounts are read at.
        worker_category: Category of the worker.
        roles: Professional profiles of the worker.
        months_at_change: Months on the eve of a cadence change, if any.

    Returns:
        The stated amount plus the CCNL amount of the increments matured
        since the fact date, never beyond the maximum count of the level.
    """
    then, extra = earned_increment_span(
        increments,
        level_code,
        earned,
        months_then,
        months_now,
        worker_category=worker_category,
        months_at_change=months_at_change,
    )
    if not extra:
        return earned.monthly

    def priced(count: int) -> Decimal:
        return _seniority_amount(
            increments,
            level_code,
            count,
            as_of,
            worker_category=worker_category,
            is_apprentice=False,
            seniority_months=_priced_months(increments, months_now),
            roles=roles,
        )

    return money(earned.monthly + priced(then + extra) - priced(then))


def earned_increment_span(
    increments: SeniorityIncrements,
    level_code: str,
    earned: EarnedIncrements,
    months_then: int,
    months_now: int,
    *,
    worker_category: WorkerCategory | None,
    months_at_change: int | None = None,
) -> tuple[int, int]:
    """Find the steps to price in addition to the stated award.

    Returns:
        The schedule count at the fact date and the extra payable count.
    """
    then, now = (
        _resolve_seniority_count(
            increments,
            level_code,
            None,
            months,
            worker_category=worker_category,
            months_at_change=months_at_change,
        )
        for months in (months_then, months_now)
    )
    room = seniority_maximum(increments, level_code, worker_category) - earned.count
    return then, max(0, min(now - then, room))


def promoted_seniority(
    increments: SeniorityIncrements,
    level_code: str,
    promotion: SeniorityPromotion | None,
    seniority: SeniorityFact,
    months_now: int,
    as_of: date,
    *,
    worker_category: WorkerCategory | None,
    roles: frozenset[str] = frozenset(),
    months_at_change: int | None = None,
) -> Decimal:
    """Return the seniority of a worker promoted since the last increment.

    The CCNL reprices the increments matured before the promotion only when
    the next one matures: until then they keep the amount they had on
    ``promotion.from_level``, itself the one of the level before when an
    earlier promotion led there with no increment since; from it every
    increment takes the amount of the level of the run.

    Args:
        increments: Seniority rules of the CCNL.
        level_code: Level of the run.
        promotion: The promotion that led to it; ``None`` prices every
            increment at ``level_code``.
        seniority: The recognised seniority, for the months on a promotion.
        months_now: Months of service on the run.
        as_of: Date the CCNL amounts are read at.
        worker_category: Category of the worker.
        roles: Professional profiles of the worker.
        months_at_change: Months on the eve of a cadence change, if any.

    Returns:
        The increments matured on the promotion at the amount they had
        while no increment matured since, else every increment at the
        amounts of ``level_code`` or, when the CCNL keeps them fixed, the
        matured ones as they were and the later ones at ``level_code``, up
        to the maximum of ``level_code`` when the CCNL counts the amount
        kept in fractions of its increment.
    """

    def matured(level: str, months: int) -> int:
        return _resolve_seniority_count(
            increments,
            level,
            None,
            months,
            worker_category=worker_category,
            months_at_change=months_at_change,
        )

    rule = increments.on_promotion

    def priced(level: str, count: int, *, promoted: bool = False) -> Decimal:
        return _seniority_amount(
            increments,
            level,
            count,
            as_of,
            worker_category=worker_category,
            is_apprentice=False,
            seniority_months=_promotion_months(increments, months_now, promoted),
            roles=roles,
        )

    def held(level: str, passage: SeniorityPromotion | None, months: int) -> Decimal:
        if passage is None:
            return priced(level, matured(level, months))
        months_then = seniority.months_at(passage.effective_on)
        kept = held(passage.from_level, passage.earlier, months_then)
        if rule is not None and rule.up_to_maximum:
            most_then = seniority_maximum(
                increments, passage.from_level, worker_category
            )
            full = matured(passage.from_level, months_then) == most_then
            start = months_then if rule.full_restarts_cadence and full else 0
            cadence = increments.cadence_months
            later = (months - start) // cadence - (months_then - start) // cadence
            most = seniority_maximum(increments, level, worker_category)
            return max(kept, min(kept + priced(level, 1) * later, priced(level, most)))
        then, now = matured(passage.from_level, months_then), matured(level, months)
        if now <= then:
            return kept
        if rule is not None and rule.kept_fixed:
            return money(kept + priced(level, now) - priced(level, then))
        return priced(level, now, promoted=True)

    return held(level_code, promotion, months_now)


def maxed_bonus(
    increments: SeniorityIncrements, seniority: SeniorityFact | None, as_of: date
) -> Decimal:
    """Return the raise of the last increment of staff long at the maximum.

    An increment first paid after the cutoff month is priced on the new table
    and takes no raise, though its two years may end before the cutoff.

    Args:
        increments: Increment rules of the CCNL.
        seniority: Recognised seniority of the worker, if known.
        as_of: Day the run prices the increments on.

    Returns:
        The monthly raise, zero when the CCNL has none, before its first day
        or for whoever was not paid the maximum in the month of the cutoff.
    """
    bonus = increments.maxed_bonus
    if bonus is None or seniority is None or as_of <= bonus.cutoff:
        return _ZERO
    earned, maximum = seniority.earned, increments.maximum_count
    if earned is not None and earned.count < maximum:
        return _ZERO
    months = seniority.service_months_on(bonus.cutoff.replace(day=1)) or 0
    return bonus.amount if months >= increments.cadence_months * maximum else _ZERO
