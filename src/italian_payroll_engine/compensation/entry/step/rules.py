"""Chains of entry steps counted in months on the level reached.

Logistica art. 6, riders: "parametro 110 che trascorsi 6 mesi passerà al
parametro 116 e trascorsi ulteriori 9 mesi passerà al parametro 119".
"""

from __future__ import annotations

from calendar import monthrange
from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.models import Level

__all__ = [
    "category_step",
    "category_undecided",
    "chain_entry",
    "hired_within_wait",
    "months_later",
    "months_on_level",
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
    if target is None or wait is None:
        return None
    if level.transition_hire_bands and any(
        band.after_months != wait for band in level.transition_hire_bands
    ):
        return None
    if level.transition_service_months is not None or level.transition_by is not None:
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


def months_on_level(level: Level, started_on: date, competence: date) -> int:
    """Return the months spent at the level a run of the month counts.

    They are those completed by the first day of the month.  A step by
    category counts those completed by the last one: the month in which the
    worker passes is paid whole at the new level (Metalmeccanica artigianato
    art. 17, the reading more favourable to the worker).

    Returns:
        Completed months, zero or less in the month the level starts.
    """
    service = SeniorityFact.since(started_on, SenioritySource.EMPLOYER_RECORDS)
    year, month = competence.year, competence.month
    if level.transition_category_months:
        return service.months_at(date(year, month, monthrange(year, month)[1]))
    return service.months_in_month(year, month)


def chain_entry(ccnl: CCNL, level: Level) -> bool:
    """Return whether the level opens a chain of steps: none leads to it.

    A worker is hired on such a level (the rider "parametro 110"), so the
    level started on the hire date.

    Returns:
        True for a stepping level no other level steps to.
    """
    stepping = steps_on_months(level) or bool(level.transition_category_months)
    return stepping and all(other.transition_to != level.code for other in ccnl.levels)


def hired_within_wait(level: Level, hired_on: date, competence: date) -> bool:
    """Return whether the hire is too recent for the level's step to have come.

    The level cannot predate the hire: hired fewer months ago than the
    step waits, the worker is still on the stated level.

    Returns:
        True for a months-on-the-level step not yet reachable, on the wait of
        the latest hire band when the clause has them; False before the first.
    """
    wait = level.transition_after_months
    if level.transition_hire_bands:
        bands = [b for b in level.transition_hire_bands if hired_on >= b.hired_from]
        latest = max(bands, key=lambda band: band.hired_from, default=None)
        wait = None if latest is None else latest.after_months
    if wait is None:
        return False
    return months_on_level(level, hired_on, competence) < wait


def category_step(
    ccnl: CCNL, category: WorkerCategory | None, contract_type: object
) -> CCNL:
    """Return the CCNL with the steps by category set to those of the worker.

    Metalmeccanica artigianato art. 17: from the sixth level to the fifth
    after 12 months for an impiegato and 24 for an operaio.  Without the
    category the longest wait holds and :func:`category_undecided` tells the
    months in which it decides the pay.  An apprentice, and a category the
    clause does not name, have no step; where it leaves out the operai or the
    impiegati (Odontotecnica: the operai alone, after 10 months), a worker of
    unknown category keeps the level and its months, with no step applied.

    Returns:
        ``ccnl`` itself when no level steps by category.
    """
    if not any(level.transition_category_months for level in ccnl.levels):
        return ccnl
    return ccnl.model_copy(
        update={
            "levels": tuple(
                _own_step(level, category, contract_type)
                if level.transition_category_months
                else level
                for level in ccnl.levels
            )
        }
    )


def _own_step(
    level: Level, category: WorkerCategory | None, contract_type: object
) -> Level:
    """Return the level with the wait of the category, or with no step.

    Returns:
        A copy of ``level``, itself when the category decides whether it steps.
    """
    months = level.transition_category_months
    if isinstance(contract_type, Apprentice) or (
        category is not None and category not in months
    ):
        return level.model_copy(
            update={"transition_to": None, "transition_category_months": {}}
        )
    if category is not None:
        return level.model_copy(update={"transition_after_months": months[category]})
    if not _names_all(months):
        return level
    return level.model_copy(update={"transition_after_months": max(months.values())})


def _names_all(months: dict[WorkerCategory, int]) -> bool:
    """Return whether the clause passes the operai and the impiegati alike.

    Returns:
        False when one of the two never steps.
    """
    return {WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO} <= months.keys()


def category_undecided(level: Level, started_on: date | None, competence: date) -> bool:
    """Return whether the months at the level need the category to be priced.

    Returns:
        True from the shortest wait to the longest one, and for good when a
        category the clause leaves out never steps.
    """
    months = level.transition_category_months
    if not months or started_on is None:
        return False
    elapsed = months_on_level(level, started_on, competence)
    if elapsed < min(months.values()):
        return False
    return elapsed < max(months.values()) or not _names_all(months)
