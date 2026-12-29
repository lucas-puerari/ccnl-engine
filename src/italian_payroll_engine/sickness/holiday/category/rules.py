"""A holiday in a sickness that one category of workers is paid in full."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.employment.fact.category.rules import CATEGORY_FACT
from italian_payroll_engine.sickness.day.rules import SickDayKind

if TYPE_CHECKING:
    from collections.abc import Callable, Iterable
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.sickness.day.rules import SickDaySegment
    from italian_payroll_engine.sickness.integration.models import SicknessRules

__all__ = ["HOLIDAY_CATEGORY_UNKNOWN", "category_holidays", "holiday_category_issue"]

#: Issue of a holiday target that goes by a category the run does not know.
HOLIDAY_CATEGORY_UNKNOWN = "absence_holiday_category_unknown"
#: Days the CCNL pays: not past the comporto, nor the days of a fixed term.
_PAID = frozenset({SickDayKind.CARENZA, SickDayKind.INDEMNIFIED})


def category_holidays(
    ccnl: CCNL,
    category: WorkerCategory | None,
    covered: Callable[[SicknessRules], frozenset[date]],
) -> frozenset[date]:
    """Return the holidays the sickness rules of some categories cover alone.

    Args:
        ccnl: The CCNL of the worker.
        category: The category of the worker, ``None`` when unknown.
        covered: The holidays of the run some sickness rules cover.

    Returns:
        The days a holiday target of ``sickness_rules_by_category`` covers
        and the general rules do not; none when the category is known.
    """
    work = ccnl.work_rules
    if category is not None or work is None:
        return frozenset()
    general = work.sickness_rules
    days: frozenset[date] = frozenset().union(
        *(covered(rules) for rules in work.sickness_rules_by_category.values())
    )
    return days if general is None else days - covered(general)


def holiday_category_issue(
    capability: str,
    days: Iterable[date],
    segments: Iterable[SickDaySegment] | None = None,
) -> CalculationIssue | None:
    """Return the issue of a holiday whose pay goes by an unknown category.

    Args:
        capability: Capability of the absence.
        days: The holidays the clause covers for some categories.
        segments: Days of the sickness; ``None`` when every one of ``days``
            is paid below the target.

    Returns:
        An incomplete issue naming ``category``, or ``None`` when every one
        of ``days`` is out of the absence or already paid in full.
    """
    asked = sorted(
        day
        for day in days
        if segments is None
        or any(
            s.first <= day <= s.last and s.kind in _PAID and s.worker_rate < 1
            for s in segments
        )
    )
    if not asked:
        return None
    named = ", ".join(day.isoformat() for day in asked)
    return CalculationIssue(
        code=HOLIDAY_CATEGORY_UNKNOWN,
        capability=capability,
        message=(
            f"the CCNL tops up a holiday in the absence ({named}) to the normal "
            "pay for some categories of workers, and neither the level nor the "
            "request gives the category: the day is paid without the top-up; "
            "state Employment.category"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=CATEGORY_FACT,
    )
