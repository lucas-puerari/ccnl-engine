"""The daily quota of the monthly pay a day of electoral duty is paid.

The quota is the monthly pay of a full month at the worker's hours
(:func:`~italian_payroll_engine.compensation.sunday_holiday.rules.monthly_pay`) over
the daily divisor of the CCNL: the one of its absence rule (Commercio art.
214: 26 "in tutti i casi") or, for a CCNL that deducts absences by the hour,
the one of its clause on the holidays on a Sunday, which pays the same
further day.  The monthly pay holds the pay share of an agreed diaria (Commercio,
operatori di vendita art. 11): the day is one of work "a tutti gli effetti"
(art. 170).  A CCNL without either and a worker paid by the hour have no
daily quota.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.unit.rules import DAILY_DIVISORS
from italian_payroll_engine.compensation.sunday_holiday.rules import (
    clause_of,
    monthly_pay,
)
from italian_payroll_engine.variable_pay.reflection.services import run_pay_share

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["PollingDutyTerms", "polling_duty_terms"]


@dataclass(frozen=True, slots=True)
class PollingDutyTerms:
    """What a day of electoral duty is paid on.

    Attributes:
        monthly: Monthly pay of a full month at the worker's hours, with the
            pay share of an agreed diaria.
        divisor: Daily divisor of the CCNL; ``None`` without a daily quota.
    """

    monthly: Decimal
    divisor: Decimal | None


def _divisor(ctx: RunContext) -> Decimal | None:
    basis = ctx.proration.hourly
    if basis is not None and basis.by_hours and basis.day_divisor is None:
        return None
    work = ctx.contract.ccnl.work_rules
    absence = None if work is None else work.absence_rules
    if absence is not None and absence.daily_divisor_method in DAILY_DIVISORS:
        return DAILY_DIVISORS[absence.daily_divisor_method]
    clause = clause_of(ctx)
    return None if clause is None else clause.divisor


def polling_duty_terms(ctx: RunContext) -> PollingDutyTerms:
    """Return what the run pays a day of electoral duty on.

    Returns:
        The monthly pay of a full month, whatever part of the month is
        employed, and the daily divisor of the CCNL.
    """
    monthly = monthly_pay(ctx.regular_chain, frozenset()) + run_pay_share(ctx)
    return PollingDutyTerms(monthly, _divisor(ctx))
