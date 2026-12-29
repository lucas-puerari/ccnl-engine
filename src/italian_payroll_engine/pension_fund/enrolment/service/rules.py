"""The month the contributions of a fund with a minimum service start in."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.fund.models import EmployerFund

__all__ = ["first_due_month", "month_number"]

_MONTHS = 12


def month_number(day: date) -> int:
    """Return the number of the month of ``day``.

    Returns:
        The months since year zero: January of every year is a multiple of 12.
    """
    return day.year * _MONTHS + day.month - 1


def first_due_month(fund: EmployerFund, service_from: date | None) -> int:
    """Return the first month whose pay owes the contributions of ``fund``.

    A fund for the workers past ``minimum_service_months`` of continuous
    service (Farmacie private art. 81) owes nothing before; the month in
    which the worker passes them is owed whole.

    Returns:
        The month, numbered by :func:`month_number`; zero, no wait, for a
        fund without a minimum service or a service not stated.
    """
    if fund.minimum_service_months is None or service_from is None:
        return 0
    return month_number(service_from) + fund.minimum_service_months
