"""The share of the reference year an elemento perequativo pays.

The worker in service on 1 January of the year (or, for an element paid to
the worker in service in the month before its month, with six months of
service by then) is owed a twelfth for each month of the year before with
more than 15 days of service or, for an element paid "in proporzione alle
giornate di effettiva prestazione" (Turismo art. 13 c. 5), the days of
employment of that year less the unpaid absence days over its days.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.equalisation.reference.rules import (
    reference_window,
)
from italian_payroll_engine.compensation.una_tantum.rules import _months
from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.equalisation.models import (
        EqualisationElement,
    )
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["served"]

_MONTHS = Decimal(12)
_ZERO = Decimal(0)


def served(
    element: EqualisationElement,
    request: PeriodCalculationRequest,
    kind: RunKind = RunKind.REGULAR,
) -> Decimal:
    """Return the share of the reference year served, nought when not owed.

    Returns:
        The months with more than 15 days of service over twelve, less those
        lost to an unprotected absence where the clause leaves them out, or, for an
        element paid on the days worked, the days of employment less the
        unpaid absence days over the days of the year; ``0`` when the worker
        is not owed it or the employment period is not stated.  Elements
        referring to the payment year count that year instead of the one
        before.
    """
    period, year = request.employment_period, request.period_id.year
    january = date(year, 1, 1)
    if period is None or not _eligible(element, period, request, january):
        return _ZERO
    if (
        element.reference_from_month is None
        and period.ended_on is not None
        and period.ended_on < january
    ):
        return _ZERO
    reference_first, last, _ = reference_window(element, request, kind)
    reference = reference_first.year
    first = max(period.started_on, reference_first)
    if (
        not element.reference_year_before or element.reference_from_month is not None
    ) and period.ended_on is not None:
        last = min(last, period.ended_on)
    if last < first:
        return _ZERO
    if not element.worked_days:
        months = len(_months(first, last, element.month_min_days))
        if element.protected_months_only:
            months -= request.prior_year.unprotected_absence_months or 0
        return Decimal(max(0, months)) / _MONTHS
    unpaid = request.prior_year.unpaid_absence_days or 0
    days = max(0, (last - first).days + 1 - unpaid)
    return Decimal(days) / Decimal(
        (date(reference, 12, 31) - date(reference, 1, 1)).days + 1
    )


def _eligible(
    element: EqualisationElement,
    period: EmploymentPeriod,
    request: PeriodCalculationRequest,
    january: date,
) -> bool:
    """Return whether the worker of ``period`` is owed the element.

    Returns:
        In service on 1 January; or, for ``in_service_month_before``, in
        service with six months of service by the first day of the month
        before the month that pays it. An element requiring service in the
        month of payment instead checks that the period overlaps that month.
    """
    if element.reference_from_month is not None:
        return period.started_on <= date(
            request.period_id.year, request.period_id.month, 1
        )
    if element.in_service_payment_month:
        year, month = request.period_id.year, request.period_id.month
        first = date(year, month, 1)
        next_month = date(year + (month == 12), month % 12 + 1, 1)
        return period.started_on < next_month and (
            period.ended_on is None or period.ended_on >= first
        )
    if not element.in_service_month_before:
        return period.started_on <= january
    year, month = request.period_id.year, request.period_id.month
    before = date(year - (month == 1), (month - 2) % 12 + 1, 1)
    six = date(before.year - (before.month <= 6), (before.month - 7) % 12 + 1, 1)
    ended = period.ended_on
    return period.started_on <= six and (ended is None or ended >= before)
