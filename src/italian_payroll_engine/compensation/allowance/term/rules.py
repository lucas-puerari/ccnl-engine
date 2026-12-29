"""Share of an allowance payable in the month of an appointment."""

from __future__ import annotations

from calendar import monthrange
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.allowance.models import Allowance
    from italian_payroll_engine.compensation.allowance.term.models import (
        AppointmentLimit,
    )


def _add_months(day: date, months: int) -> date:
    """Move a date by calendar months, shortening to the last valid day.

    Returns:
        The corresponding day in the later calendar month.
    """
    year, month = divmod(day.month - 1 + months, 12)
    year, month = day.year + year, month + 1
    return date(year, month, min(day.day, monthrange(year, month)[1]))


def _academic_start(day: date, first_month: int) -> date:
    """Return the first day of the academic year containing ``day``.

    Returns:
        The first day on or before ``day`` of that year.
    """
    return date(day.year - (day.month < first_month), first_month, 1)


def appointment_share(
    limit: AppointmentLimit, hired_on: date | None, as_of: date
) -> Decimal:
    """Return the share payable in ``as_of``'s month, one day a thirtieth.

    Returns:
        The days before the tenth-month boundary over thirty, capped at
        one; zero if the start of this employment was not stated. The limit
        restarts each academic year, from the later of its start and hire.
    """
    if hired_on is None:
        return Decimal(0)
    month = as_of.replace(day=1)
    start = max(hired_on, _academic_start(month, limit.year_start_month))
    cutoff = _add_months(start, limit.months)
    if cutoff <= month:
        return Decimal(0)
    if cutoff >= _add_months(month, 1):
        return Decimal(1)
    return Decimal(min((cutoff - month).days, 30)) / Decimal(30)


def fixed_term_share(
    allowance: Allowance,
    fixed_term: bool,
    roles: frozenset[str],
    hired_on: date | None,
    as_of: date,
) -> Decimal:
    """Return the eligible share of an allowance for an appointment.

    Returns:
        One for a permanent worker, zero for an ineligible appointment,
        or the paid part of the month under its optional appointment limit.
    """
    if not fixed_term:
        return Decimal(1)
    if allowance.permanent_only:
        return Decimal(0)
    if allowance.fixed_term_role is not None and allowance.fixed_term_role not in roles:
        return Decimal(0)
    if allowance.fixed_term_roles and roles.isdisjoint(allowance.fixed_term_roles):
        return Decimal(0)
    limit = allowance.fixed_term_limit
    if limit is not None and limit.role in roles:
        return appointment_share(limit, hired_on, as_of)
    return Decimal(1)
