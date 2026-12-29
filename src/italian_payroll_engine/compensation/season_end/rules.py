"""The months and the days of a season."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.leave.accrual.rules import month_service

__all__ = ["season_months"]

_ZERO, _ONE = Decimal(0), Decimal(1)


def season_months(
    started_on: date, ended_on: date, absent: frozenset[date], day_divisor: Decimal
) -> Decimal:
    """Return the calendar months of a contract, a fraction by its days.

    A month the contract holds from its first to its last day counts whole.
    Of any other the days from Monday to Saturday count, less those
    ``absent``, each one over ``day_divisor``.

    Returns:
        The months with their fractions.
    """
    period = EmploymentPeriod(started_on, ended_on)
    months, year, month = _ZERO, started_on.year, started_on.month
    while (year, month) <= (ended_on.year, ended_on.month):
        held = month_service(year, month, period, frozenset(), known=True)
        if held.whole:
            months += _ONE
        else:
            present = month_service(year, month, period, absent, known=True)
            months += min(_ONE, present.working / day_divisor)
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return months
