"""Reference window and payment year for an annual equalisation element."""

from __future__ import annotations

from datetime import date, timedelta
from typing import TYPE_CHECKING

from italian_payroll_engine.run.models import RunKind

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.equalisation.models import (
        EqualisationElement,
    )
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


def reference_window(
    element: EqualisationElement, request: PeriodCalculationRequest, kind: RunKind
) -> tuple[date, date, int]:
    """Return inclusive reference dates and the year that pays them.

    A termination on or after the payment month settles the new reference
    period, payable next year, rather than paying the completed one twice.
    Earlier terminations settle the period payable this year. Ordinary
    elements without a reference start month retain their calendar window.

    Returns:
        The inclusive first and last day, and the payment year.
    """
    year, month = request.period_id.year, request.period_id.month
    payment_month = element.paid_in_month or month
    if element.reference_from_month is None:
        reference_year = year - element.reference_year_before
        return date(reference_year, 1, 1), date(reference_year, 12, 31), year
    payment_year = year + int(kind is RunKind.TERMINATION and month >= payment_month)
    first = date(payment_year - 1, element.reference_from_month, 1)
    last = date(payment_year, payment_month, 1) - timedelta(days=1)
    if kind is RunKind.TERMINATION and request.employment_period is not None:
        last = min(last, request.employment_period.ended_on or last)
    return first, last, payment_year
