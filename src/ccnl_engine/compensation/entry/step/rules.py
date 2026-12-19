"""Chains of entry steps counted in months on the level reached.

Logistica art. 6, riders: "parametro 110 che trascorsi 6 mesi passerà al
parametro 116 e trascorsi ulteriori 9 mesi passerà al parametro 119".
"""

from __future__ import annotations

from calendar import monthrange
from datetime import date
from typing import TYPE_CHECKING

from ccnl_engine.seniority.inputs import SeniorityFact, SenioritySource

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.compensation.models import Level

__all__ = [
    "chain_entry",
    "hired_within_wait",
    "months_later",
    "step_started_on",
    "steps_on_months",
]


def step_started_on(
    ccnl: CCNL, stated: Level, effective: Level, started_on: date | None
) -> date | None:
    """Return the day the run's level started, for a chain of entry steps.

    A level reached in a chain whose own next step counts months on it
    (Logistica art. 6, riders) started when the previous step was reached:
    the stated start moved by the months of each step walked.  Any other
    level keeps the stated start.

    Returns:
        The start of ``effective``, ``started_on`` when it is not mid-chain.
    """
    if (
        started_on is None
        or stated.code == effective.code
        or not steps_on_months(effective)
    ):
        return started_on
    level, day = stated, started_on
    while level.code != effective.code and (step := _step(level)) is not None:
        target, wait = step
        day = months_later(day, wait)
        level = ccnl.level_by_code(target)
    return day if level.code == effective.code else started_on


def steps_on_months(level: Level) -> bool:
    """Return whether the level steps on after months spent on it.

    Returns:
        True for a level with a plain months-on-the-level step.
    """
    return _step(level) is not None


def _step(level: Level) -> tuple[str, int] | None:
    """Return the target and the months of a plain months-on-the-level step.

    Returns:
        ``(target, months)``, ``None`` for a level without such a step.
    """
    target, wait = level.transition_to, level.transition_after_months
    if (
        target is None
        or wait is None
        or level.transition_hire_bands
        or level.transition_service_months is not None
        or level.transition_by is not None
    ):
        return None
    return target, wait


def months_later(day: date, months: int) -> date:
    """Return ``day`` moved by ``months``, on the last day of a shorter month.

    Returns:
        The same day of the month ``months`` later, or the month's last day.
    """
    year, month = divmod(day.month - 1 + months, 12)
    year, month = day.year + year, month + 1
    return date(year, month, min(day.day, monthrange(year, month)[1]))


def chain_entry(ccnl: CCNL, level: Level) -> bool:
    """Return whether the level opens a chain of steps: none leads to it.

    A worker is hired on such a level (the rider "parametro 110"), so the
    level started on the hire date.

    Returns:
        True for a stepping level no other level steps to.
    """
    return steps_on_months(level) and all(
        other.transition_to != level.code for other in ccnl.levels
    )


def hired_within_wait(level: Level, hired_on: date, competence: date) -> bool:
    """Return whether the hire is too recent for the level's step to have come.

    The level cannot predate the hire: hired fewer months ago than the
    step waits, the worker is still on the stated level.

    Returns:
        True for a plain months-on-the-level step not yet reachable.
    """
    wait = level.transition_after_months
    if wait is None or level.transition_hire_bands:
        return False
    service = SeniorityFact.since(hired_on, SenioritySource.EMPLOYER_RECORDS)
    return service.months_in_month(competence.year, competence.month) < wait
