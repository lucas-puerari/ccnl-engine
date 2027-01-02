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

    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.seniority.models import SeniorityIncrements
    from italian_payroll_engine.seniority.promotion.inputs import SeniorityPromotion


def restart_passage(
    rules: SeniorityIncrements,
    level: str,
    fact: SeniorityFact | None,
    hired: date | None,
) -> SeniorityPromotion | None:
    """Find the passage that anchors the clock of the current level.

    Returns:
        The earliest relevant nomination (or the first recorded passage
        within the restart grades if there is no earlier nomination),
        or None if the worker has no automatic restart rule.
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
    return nomination


def _nomination_months(
    rules: SeniorityIncrements,
    level: str,
    fact: SeniorityFact,
    hired: date | None,
    day: date,
) -> int | None:
    """Age the nomination clock to an actual day, not a calendar month.

    Returns:
        Adjusted completed months, or None when no nominated clock applies.
    """
    passage = restart_passage(rules, level, fact, hired)
    if (
        passage is None
        or passage.from_level in rules.restart_on_promotion
        or day < passage.effective_on
    ):
        return None
    anchor = SeniorityFact.since(passage.effective_on, fact.source)
    months = anchor.months_at(day)
    freezes = freezes_of_hire(freezes_at(rules, level), months, day, hired)
    return max(
        0,
        matured_without_freeze(months, freezes, anchor, day)
        + (fact.step_months_adjustment or 0),
    )


def promotion_months(
    rules: SeniorityIncrements,
    level: str,
    fact: SeniorityFact | None,
    hired: date | None,
    day: date,
    *,
    category: WorkerCategory | None = None,
    ended_on: date | None = None,
) -> int | None:
    """Count months from the nomination rather than hire in restart grades.

    Returns:
        The age of the nomination clock at the run's step cutoff, or None
        without a qualifying nomination.
    """
    if fact is None:
        return None
    cutoff = step_service_date(day, rules.step_start.for_category(category), ended_on)
    return _nomination_months(rules, level, fact, hired, cutoff)


def award_months(
    rules: SeniorityIncrements,
    level: str,
    fact: SeniorityFact,
    hired: date | None,
    service: int,
    reset: int | None,
    *,
    category: WorkerCategory | None = None,
) -> tuple[int, int]:
    """Choose the clocks used to price steps after a stated award.

    Returns:
        The months actually completed on the award date and payable at the
        run, using the nomination when it restarts the clock.
    """
    if reset is not None:
        return _nomination_months(rules, level, fact, hired, fact.as_of) or 0, reset
    then = fact.months
    if rules.step_start.for_category(category) == "same_month":
        then = max(0, then + (fact.step_months_adjustment or 0))
    return then, service
