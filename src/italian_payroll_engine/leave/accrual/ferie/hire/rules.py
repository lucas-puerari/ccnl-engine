"""Calendar-year hiring exceptions to the usual ferie accrual."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.leave.accrual.models import AccrualFacts
    from italian_payroll_engine.leave.models import HireYearLeave, LeaveRules

_TWELVE = Decimal(12)


def _exception_days(
    rule: HireYearLeave | None,
    facts: AccrualFacts,
    hired: date,
    ordinary: Decimal,
    disabled_days: Decimal | None,
) -> Decimal:
    if rule is not None:
        if rule.cap_days is not None:
            if disabled_days is not None:
                return disabled_days * _TWELVE / Decimal(13 - hired.month)
            rate = rule.annual_days / _TWELVE
            remaining = rule.cap_days - rate * (facts.month - hired.month)
            return max(Decimal(0), min(rule.annual_days, remaining * _TWELVE))
        ordinary = rule.annual_days
    if disabled_days is None:
        return ordinary
    return max(ordinary, disabled_days * _TWELVE / Decimal(13 - hired.month))


def hire_year_credit(
    rules: LeaveRules,
    facts: AccrualFacts,
    days: Decimal,
    credited: Decimal,
    exact: bool,
) -> tuple[Decimal, Decimal, bool]:
    """Apply the calendar-year rules for the month being accrued.

    Returns:
        The annualized days, month credit, and certainty of the credit.
    """
    hired = facts.hired_on
    if hired is None or hired.year != facts.year:
        return days, credited, exact
    roles = facts.roles or ()
    rule = rules.hire_year
    if rule is not None and rule.role is not None and rule.role not in roles:
        rule = None
    minimum = rules.first_year_disabled_minimum
    disabled_days = (
        minimum[0 if hired.month <= 6 else 1]
        if minimum is not None and "disabled_law_68" in roles
        else None
    )
    days = _exception_days(rule, facts, hired, days, disabled_days)
    counts_fraction = disabled_days is not None or rule is not None
    if counts_fraction and facts.month == hired.month and facts.service.served:
        credited, exact = Decimal(1), facts.service.known
    return days, credited, exact
