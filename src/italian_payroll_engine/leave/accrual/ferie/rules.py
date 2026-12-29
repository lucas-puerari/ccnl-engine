"""The leave year a day belongs to."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.leave.models import LeaveRules

__all__ = ["leave_year"]


def leave_year(rules: LeaveRules | None, day: date) -> int:
    """Return the year of the balances the leave of ``day`` is counted in.

    Returns:
        The year :meth:`~.models.FerieAccrual.year_of` names, the calendar
        year for a CCNL that states no accrual.
    """
    accrual = None if rules is None else rules.ferie_accrual
    return day.year if accrual is None else accrual.year_of(day)
