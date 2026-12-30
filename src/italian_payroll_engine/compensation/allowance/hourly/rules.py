"""Pay role allowances quoted per hour on hours paid in a run."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.pay_item.rounding.policies import money


def pay_hourly_allowances(
    chain: MonthlyPayChain, hours: Decimal | None, as_of: date
) -> MonthlyPayChain:
    """Replace zero monthly placeholders with the per-hour earned amounts.

    Returns:
        A chain with hourly allowances earned on the stated paid hours;
        without hours, no hourly amount is inferred. The caller applies this
        only after deciding that the run posts the month's pay.

    Raises:
        MissingRequiredFactError: An active hourly allowance has no paid hours.
    """
    if hours is None:
        if any(a.hourly is not None for a, _ in chain.allowances):
            msg = "hourly role allowance requires paid hours in PeriodFacts"
            raise MissingRequiredFactError(msg, feature="base_salary")
        return chain
    return replace(
        chain,
        allowances=tuple(
            (a, money(a.hourly.value_at(as_of) * _counted(a, hours)))
            if a.hourly
            else (a, value)
            for a, value in chain.allowances
        ),
    )


def _counted(allowance: Allowance, hours: Decimal) -> Decimal:
    """Return the hours of the month the clause of ``allowance`` pays.

    Returns:
        ``hours``, or its ``month_hours_cap`` when they are more.
    """
    cap = allowance.month_hours_cap
    return hours if cap is None else min(hours, Decimal(cap))
