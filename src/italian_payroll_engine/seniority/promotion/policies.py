"""Restart the increment clock on a qualifying change of grade."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.seniority.freeze.rules import (
    freezes_at,
    freezes_of_hire,
    months_without_freeze,
)

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.seniority.inputs import SeniorityFact
    from italian_payroll_engine.seniority.models import SeniorityIncrements


def promotion_months(
    rules: SeniorityIncrements,
    level: str,
    fact: SeniorityFact | None,
    hired: date | None,
    day: date,
) -> int | None:
    """Count months from the nomination rather than hire in restart grades.

    A nomination on 15 March 2022 first pays a EUR 109.61 step on 1 March
    2026; the seventh step is EUR 767.27 in total, the eighth adds zero.
    Earlier certified cohorts retain their own rules and recorded awards.

    Returns:
        The age of the new clock in convention months, or None without a
        qualifying nomination.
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
    while nomination.from_level in rules.restart_on_promotion:
        if nomination.earlier is None:
            return None
        nomination = nomination.earlier
    start = nomination.effective_on
    months = (day.year - start.year) * 12 + day.month - start.month
    if months < 0:
        return None
    freezes = freezes_of_hire(freezes_at(rules, level), months, day, hired)
    return months_without_freeze(months, freezes, start.replace(day=1), day)


def award_months(
    rules: SeniorityIncrements,
    level: str,
    fact: SeniorityFact,
    hired: date | None,
    service: int,
    reset: int | None,
) -> tuple[int, int]:
    """Choose the clocks used to price steps after a stated award.

    Returns:
        The months at the award and on the run, measured on the nomination
        clock when it restarts, otherwise on the original service clock.
    """
    if reset is None:
        return fact.months, service
    return promotion_months(rules, level, fact, hired, fact.as_of) or 0, reset
