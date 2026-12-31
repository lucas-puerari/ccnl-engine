"""The pay of hours of an insured permit or rest, at the CCNL hourly base.

An hour is the hourly base of the CCNL on its day
(:class:`~italian_payroll_engine.working_time.hourly.policies.HourlyTerms`), deducted
and paid back alike, without the benefits in kind of the global pay: the run
pays them no cash to take off.  Where the engine cannot derive that base the hours
post nothing and the caller records an ``incomplete`` rule issue.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.working_time.hourly.components.rules import in_kind
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.hours.inputs import LeaveHours
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

__all__ = ["hours_pay"]

_ZERO = Decimal(0)
_WHOLE = HourlyBaseMethod.GROSS_INCL_ALLOWANCES
_BASE_FIELD = "the hourly base of LeaveHours.hours"


def hours_pay(
    items: tuple[LeaveHours, ...],
    span: tuple[date, date],
    hourly: HourlyTerms,
    capability: str,
    code: str,
    *,
    whole: bool = False,
) -> Decimal | CalculationIssue:
    """Return the pay of the hours of ``items`` in ``span``, or why not.

    Args:
        items: The hours of leave.
        span: First and last day of the month they count in.
        hourly: The hourly base of the run.
        capability: Capability of the leave.
        code: Code of the issue of a base that cannot be derived.
        whole: Whether the hour is of every monthly element, as the leaves a
            public administration pays ("l'intera retribuzione"), and not of
            those of the overtime hour.

    Returns:
        Each hour at the CCNL hourly base of its day, rounded once; the
        ``incomplete`` issue ``code`` when a base cannot be derived.
    """
    total = _ZERO
    for item in items:
        if not span[0] <= item.day <= span[1]:
            continue
        try:
            base = (
                hourly.base(item.day, _BASE_FIELD, capability, _WHOLE, excluded=())
                if whole
                else hourly.base(item.day, _BASE_FIELD, capability)
            )
            cash = base.without(in_kind(hourly.chain))
        except MissingRuleError as error:
            return CalculationIssue(
                code=code,
                message=f"the hours post nothing: {error.detail}",
                status=CalculationStatus.INCOMPLETE,
                capability=capability,
                cause=IssueCause.RULE,
            )
        total += cash.rate * item.hours
    return money(total)
