"""When a level of a CCNL may be paid: the rule shared by catalog and payslip."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.run.types import PeriodId

__all__ = ["competence_day", "level_in_force"]


def competence_day(period: PeriodId) -> date:
    """Return the day a run of *period* checks the validity of its level.

    Returns:
        The first day of the competence month, as the payslip takes it.
    """
    return date(period.year, period.month, 1)


def level_in_force(level: Level, competence: date) -> bool:
    """Return whether a run of *competence* may pay *level*.

    A level with a ``valid_until`` ceases on that day, exclusive: a run whose
    competence day falls on or after it rejects the level.

    Args:
        level: The level of the CCNL data.
        competence: First day of the competence month of the run.

    Returns:
        ``False`` once the level has ceased, ``True`` otherwise.
    """
    return level.valid_until is None or competence < level.valid_until
