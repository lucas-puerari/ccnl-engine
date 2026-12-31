"""The base of a medical permit and the allowance of a marriage leave."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.base.rules import (
    payments_before,
    run_daily_base,
)
from italian_payroll_engine.absence.insured.maternity.base.rules import (
    maternity_daily_base,
)
from italian_payroll_engine.absence.insured.permit.inputs import FEATURE
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.permit.inputs import (
        DisabilityPermitEvent,
    )
    from italian_payroll_engine.absence.insured.permit.models import MarriageLeaveRates
    from italian_payroll_engine.absence.insured.rules import MonthPay
    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

__all__ = [
    "PERMIT_BASE_UNKNOWN",
    "hourly_marriage_pay",
    "marriage_allowance",
    "medical_base",
]

#: A medical permit without the pay of the month before.
PERMIT_BASE_UNKNOWN = "permit_base_pay_unknown"
#: Divisor of the pay of the run while the month before is not stated.
_MONTH_DAYS = 30
#: Working days of a week the worker does not state.
_SHORT_WEEK = 5
_HOUR_FIELD = "the hourly base of a marriage leave"


def medical_base(
    event: DisabilityPermitEvent, terms: InsuredTerms, pay: MonthPay
) -> tuple[Decimal, tuple[CalculationIssue, ...]]:
    """Return the INPS pay of an hour of a medical permit, and what it lacks.

    INPS circ. 152/2025 par. 3: "la retribuzione oraria dividendo la RMGG per
    il numero di ore lavorative previste giornalmente".  The average daily
    pay is that of the sickness.

    Returns:
        The average daily pay over the hours of a working day; with the
        provisional issue naming ``permit_base_pay`` when the pay of the
        month before gives no average: the pay of the run stands for it.
    """
    week = terms.contract_hours or terms.weekly_hours
    daily_hours = week / (terms.week_days or _SHORT_WEEK)
    daily = maternity_daily_base(
        event.permit_base_pay, terms.category, payments_before(terms, event.event_date)
    )[0]
    if daily is not None:
        return daily / daily_hours, ()
    issue = CalculationIssue(
        code=PERMIT_BASE_UNKNOWN,
        message=(
            "INPS pays the hours on the average daily pay of the month before "
            "(DisabilityPermitEvent.permit_base_pay), which the permit does not "
            "state in full; they are computed on the pay of the run meanwhile"
        ),
        status=CalculationStatus.PROVISIONAL,
        capability="disability_permits",
        fact="permit_base_pay",
    )
    return run_daily_base(pay, _MONTH_DAYS) / daily_hours, (issue,)


def marriage_allowance(
    pay: MonthPay, rates: MarriageLeaveRates, *, net_basis: bool
) -> tuple[Decimal, Decimal, Decimal]:
    """Return the INPS allowance of a marriage leave and the pay it replaces.

    A day is a twenty-sixth of the month: eight consecutive days hold the
    seven of the allowance beside a Sunday.

    Returns:
        ``(days, allowance, replaced)``: the days paid, their pay, and
        the gross pay the allowance stands for: itself, or on a net basis the
        pay that leaves as much after the worker's contributions.
    """
    days = Decimal(rates.paid_days)
    allowance = money(pay.monthly * days / rates.month_days)
    replaced = min(money(pay.grossed(allowance, net_basis=net_basis)), pay.monthly)
    return days, allowance, replaced


def hourly_marriage_pay(
    hourly: HourlyTerms,
    terms: InsuredTerms,
    rates: MarriageLeaveRates,
    hours: Decimal,
    day: date,
) -> tuple[Decimal, Decimal, Decimal]:
    """Return what a worker paid by the hour is owed for a marriage leave.

    The run pays the hours worked alone, so the whole pay of the leave is due
    beside them: the INPS allowance, seven twenty-sixths of the month of the
    same hour, and the rest from the employer.

    Returns:
        ``(days, allowance, top_up)``: the days INPS pays, their pay, and what
        is left of ``hours`` at the hour of the premiums, both in proportion
        to a part time.
    """
    share = terms.part_time or Decimal(1)
    rate = hourly.base(day, _HOUR_FIELD, FEATURE, supplement=True).rate * share
    days = Decimal(rates.paid_days)
    allowance = money(rate * terms.hourly_divisor * days / rates.month_days)
    return days, allowance, money(rate * hours) - allowance
