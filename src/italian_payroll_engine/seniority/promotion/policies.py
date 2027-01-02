"""Restart the increment clock on a qualifying change of grade."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.seniority.freeze.rules import (
    freezes_at,
    freezes_of_hire,
    matured_without_freeze,
)
from italian_payroll_engine.seniority.inputs import SeniorityFact
from italian_payroll_engine.seniority.maturation.rules import step_service_date

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.seniority.models import SeniorityIncrements, StepTiming
    from italian_payroll_engine.seniority.promotion.inputs import SeniorityPromotion


def restart_passage(
    rules: SeniorityIncrements,
    level: str,
    fact: SeniorityFact | None,
    hired: date | None,
    *,
    require_start: bool = False,
) -> SeniorityPromotion | None:
    """Find the passage that anchors the clock of the current level.

    Returns:
        The earliest relevant nomination (or the first recorded passage
        within the restart grades if no earlier nomination is known and
        ``require_start`` is false), or None without a matching passage.
    """
    if (
        level not in rules.restart_on_promotion
        or fact is None
        or fact.promotion is None
    ):
        return None
    cutoff = rules.promotion_restart_hired_after
    if cutoff is not None and (hired is None or hired <= cutoff):
        return None
    nomination = fact.promotion
    while (
        nomination.from_level in rules.restart_on_promotion
        and nomination.earlier is not None
    ):
        nomination = nomination.earlier
    if require_start and nomination.from_level in rules.restart_on_promotion:
        return None
    return nomination


def legacy_promotion_clocks(
    rules: SeniorityIncrements,
    level: str,
    fact: SeniorityFact,
    hired: date | None,
    pay: date,
    timing: StepTiming,
    service: int,
) -> tuple[int | None, tuple[int, int]]:
    """Age a legacy clock at the pay cutoff and on the actual award date.

    Returns:
        Any nomination override, and the award/run pair for stated steps.
    """
    passage = restart_passage(rules, level, fact, hired, require_start=True)
    cutoff = step_service_date(pay, timing)
    if passage is None or cutoff < passage.effective_on:
        return None, (fact.months, service)
    anchor = SeniorityFact.since(passage.effective_on, fact.source)

    def months_at(day: date) -> int:
        months = anchor.service_months_on(day)
        if months is None:
            return 0
        freezes = freezes_of_hire(freezes_at(rules, level), months, day, hired)
        return max(
            0,
            matured_without_freeze(months, freezes, anchor, day)
            + (fact.step_months_adjustment or 0),
        )

    now = months_at(cutoff)
    return now, (months_at(fact.as_of), now)
