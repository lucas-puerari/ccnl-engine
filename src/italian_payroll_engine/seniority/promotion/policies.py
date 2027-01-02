"""Restart the increment clock on a qualifying change of grade."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.seniority.freeze.rules import (
    freezes_at,
    freezes_of_hire,
    months_without_freeze,
)
from italian_payroll_engine.seniority.rules import _resolve_seniority_count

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
    start = fact.promotion.effective_on
    months = (day.year - start.year) * 12 + day.month - start.month
    if fact.promotion.from_level == level or months < 0:
        return None
    freezes = freezes_of_hire(freezes_at(rules, level), months, day, hired)
    return months_without_freeze(months, freezes, start.replace(day=1), day)


def converted_award_missing(
    rules: SeniorityIncrements,
    level: str,
    fact: SeniorityFact | None,
    hired: date | None,
    day: date,
) -> bool:
    """Check that a restart does not silently discard a possible award.

    Returns:
        True when the conversion clause applies and the service on nomination
        could already have earned an increment at the previous level.
    """
    if not rules.convert_steps_on_restart or fact is None or fact.earned is not None:
        return False
    promotion = fact.promotion
    if promotion is None or promotion_months(rules, level, fact, hired, day) is None:
        return False
    months = fact.service_months_on(promotion.effective_on) or 0
    return _resolve_seniority_count(rules, promotion.from_level, None, months) > 0
