"""Chains of entry steps counted in months on the level reached.

Logistica art. 6, riders: "parametro 110 che trascorsi 6 mesi passerà al
parametro 116 e trascorsi ulteriori 9 mesi passerà al parametro 119".
"""

from __future__ import annotations

from calendar import monthrange
from datetime import date
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.compensation.models import Level

__all__ = ["months_later", "step_started_on", "steps_on_months"]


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
    while level.code != effective.code and steps_on_months(level):
        wait = level.transition_after_months
        target = level.transition_to
        if wait is None or target is None:
            return started_on
        day = months_later(day, wait)
        level = ccnl.level_by_code(target)
    return day if level.code == effective.code else started_on


def steps_on_months(level: Level) -> bool:
    """Return whether the level steps on after months spent on it.

    Returns:
        True for a level with a plain months-on-the-level step.
    """
    return (
        level.transition_to is not None
        and level.transition_after_months is not None
        and not level.transition_hire_bands
        and level.transition_service_months is None
        and level.transition_by is None
    )


def months_later(day: date, months: int) -> date:
    """Return ``day`` moved by ``months``, on the last day of a shorter month.

    Returns:
        The same day of the month ``months`` later, or the month's last day.
    """
    year, month = divmod(day.month - 1 + months, 12)
    year, month = day.year + year, month + 1
    return date(year, month, min(day.day, monthrange(year, month)[1]))
